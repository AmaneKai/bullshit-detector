from __future__ import annotations

import json
from pathlib import Path
from typing import Annotated

import pandas as pd
import typer
import yaml
from uc_core import common
from uc_core.tables import read_table, write_table

from uc_language import config
from uc_language.annotation import (
    best_threshold,
    consensus,
    key_sheet,
    new_claims_only,
    next_sheet_path,
    pair_agreement,
    read_tagging_sheets,
    sheet_rows,
    sweep_thresholds,
    tagging_sheet,
    tfidf_sweep,
    write_tagging_sheets,
)
from uc_language.audio import (
    claim_times,
    cut_clips,
    decode_session,
    read_wav,
    transcript_lines,
    words_for,
    write_wav,
)
from uc_language.claims import claims_from_words
from uc_language.nli import (
    CachedScorer,
    NliChecker,
    decide,
    load_keys,
    pair_scores,
    unsupported_levels,
)

app = typer.Typer(
    help="Language branch (Team L): transcript to Unsupported Level.", no_args_is_help=True
)


def resolve(path: str | Path) -> Path:
    path = Path(path)
    return path if path.is_absolute() else common.repo_root() / path


def read_input(inputs: dict, name: str, table: str) -> pd.DataFrame:
    return read_table(resolve(inputs[name]), table)


@app.callback()
def main() -> None:
    pass


def repo_relative(path: Path) -> str:
    root = common.repo_root()
    return str(path.relative_to(root)) if path.is_relative_to(root) else str(path)


@app.command(
    "session",
    help="Convert a session recording to 16 kHz mono and write a timestamped transcript.",
)
def run_session(
    audio: Annotated[Path, typer.Option(help="Session recording (m4a, mp4, wav).")],
    session_id: Annotated[str, typer.Option(help="Short ID for the session, such as S01.")],
    out: Annotated[Path, typer.Option(help="Folder for session files.")] = Path(
        "data/interim/sessions"
    ),
) -> None:
    folder = resolve(out)
    wav_path = write_wav(folder / f"{session_id}.wav", decode_session(audio))
    words = words_for([(session_id, wav_path)], folder / "transcripts.json")[session_id]
    lines = transcript_lines(words)
    (folder / f"{session_id}.txt").write_text("\n".join(lines) + "\n")
    typer.echo(f"{wav_path} and {session_id}.txt written; {len(lines)} sentences")


@app.command(
    "cut",
    help="Cut session audio into one clip per participant and round, and write the clips table.",
)
def run_cut(
    segments: Annotated[Path, typer.Option(help="CSV of segments to keep.")] = Path(
        "data/interim/segments.csv"
    ),
    sessions: Annotated[Path, typer.Option(help="Folder with <session_id>.wav files.")] = Path(
        "data/interim/sessions"
    ),
    raw_out: Annotated[Path, typer.Option(help="Folder for the clip audio.")] = Path(
        "language/clipped"
    ),
    clips_out: Annotated[Path, typer.Option(help="Path of the clips table.")] = Path(
        "data/interim/clips.csv"
    ),
) -> None:
    table = pd.read_csv(resolve(segments))
    waves = {
        name: read_wav(resolve(sessions) / f"{name}.wav")
        for name in sorted(set(table["session_id"]))
    }
    clips, clip_waves = cut_clips(table, waves)
    audio_paths = {
        clip_id: write_wav(resolve(raw_out) / f"{clip_id}.wav", samples)
        for clip_id, samples in clip_waves.items()
    }
    clips["audio_path"] = clips["clip_id"].map(lambda c: repo_relative(audio_paths[c]))
    write_table(clips, resolve(clips_out), "clips")
    typer.echo(f"{len(clips)} clips written to {resolve(clips_out)}")


@app.command(
    "transcribe",
    help="Transcribe every clip, split it into claims, and write words and claims.",
)
def run_transcribe(
    clips: Annotated[Path, typer.Option(help="Path to the clips table.")],
    out: Annotated[Path, typer.Option(help="Folder for words and claims.")],
) -> None:
    clips_table = read_table(resolve(clips), "clips")
    words = words_for(
        ((row.clip_id, resolve(row.audio_path)) for row in clips_table.itertuples()),
        common.interim_dir() / "transcripts.json",
    )
    word_rows = [w.model_dump() for items in words.values() for w in items]
    claim_rows = [
        c.model_dump()
        for clip_id, items in words.items()
        for c in claims_from_words(clip_id, items)
    ]
    write_table(pd.DataFrame(word_rows), out / "words.csv", "words")
    write_table(pd.DataFrame(claim_rows), out / "claims.csv", "claims")
    typer.echo(f"{len(word_rows)} words and {len(claim_rows)} claims written to {out}")


@app.command(
    "nli",
    help=(
        "Run NLI on every claim. Compare each threshold and the TF-IDF baseline with the humans."
        " Write the Unsupported Level per clip at the best threshold."
    ),
)
def run_nli(
    config_path: Annotated[Path, typer.Option("--config", help="Experiment config (YAML).")],
    out: Annotated[Path, typer.Option(help="Output folder of the run.")],
) -> None:
    cfg = yaml.safe_load(config_path.read_text())
    inputs = cfg["inputs"]
    claims = read_input(inputs, "claims", "claims")
    clips = read_input(inputs, "clips", "clips")
    keys = load_keys(resolve(inputs["keys"]))
    human_path = resolve(inputs["human"])
    if human_path.is_file():
        human, pending = consensus(read_table(human_path, "claim_human"))
    else:
        human, pending = pd.DataFrame(columns=["claim_id", "label"]), []
    if pending:
        typer.echo(f"{len(pending)} claims need a tie-breaker and are left out of the metrics")
    with_program = claims.merge(clips[["clip_id", "program_id"]], on="clip_id")
    unknown = sorted(set(with_program["program_id"]) - set(keys))
    if unknown:
        raise typer.BadParameter(f"no answer key for programs: {unknown}")
    checkpoint = cfg.get("model", {}).get("checkpoint", config.NLI_MODEL)
    scorer = CachedScorer(
        lambda: NliChecker(checkpoint), common.interim_dir() / "nli_scores.json", checkpoint
    )
    scores = {}
    for number, row in enumerate(with_program.itertuples(), start=1):
        key = keys[row.program_id]
        scores[row.claim_id] = pair_scores(scorer, row.text, key.facts, key.not_in_code)
        if number % 25 == 0 or number == len(with_program):
            typer.echo(f"scored {number} of {len(with_program)} claims")
    scorer.save()
    out.mkdir(parents=True, exist_ok=True)

    if human.empty:
        threshold = config.ENTAILMENT_THRESHOLD
        table = pd.DataFrame(
            [decide(claim_id, s, threshold).model_dump() for claim_id, s in scores.items()]
        )
        levels = unsupported_levels(claims, table)
        write_table(table, out / f"claim_nli_{threshold}.csv", "claim_nli")
        write_table(levels, out / "unsupported.csv", "unsupported")
        typer.echo(f"PREVIEW: no human tags yet, so no metrics. Threshold {threshold}.")
        typer.echo(levels.round(3).to_string(index=False))
        return

    metrics, tables = sweep_thresholds(scores, human, cfg["sweep"]["entailment_threshold"])
    ablation, _ = sweep_thresholds(
        scores, human, cfg["sweep"]["entailment_threshold"], use_not_in_code=False
    )
    baseline = tfidf_sweep(
        with_program,
        keys,
        human,
        cfg.get("baseline", {}).get("similarity_threshold", config.TFIDF_THRESHOLDS),
    )
    best = best_threshold(metrics, "entailment_threshold")
    levels = unsupported_levels(claims, tables[best])

    metrics.to_csv(out / "sweep.csv", index=False)
    (out / "sweep.json").write_text(json.dumps(metrics.to_dict("records"), indent=2) + "\n")
    ablation.to_csv(out / "sweep_without_not_in_code.csv", index=False)
    baseline.to_csv(out / "baseline_tfidf.csv", index=False)
    for threshold, table in tables.items():
        write_table(table, out / f"claim_nli_{threshold}.csv", "claim_nli")
    write_table(levels, out / "unsupported.csv", "unsupported")

    typer.echo("NLI:")
    typer.echo(metrics.round(3).to_string(index=False))
    typer.echo("NLI without the not_in_code rule:")
    typer.echo(ablation.round(3).to_string(index=False))
    typer.echo("TF-IDF baseline:")
    typer.echo(baseline.round(3).to_string(index=False))
    typer.echo(f"Unsupported Level per clip, NLI at threshold {best} (highest kappa):")
    if set(claims["claim_id"]) <= set(human["claim_id"]):
        from_humans = unsupported_levels(claims, human)[["clip_id", "unsupported_level"]]
        levels = levels.merge(from_humans, on="clip_id", suffixes=("", "_human"))
        levels.to_csv(out / "unsupported_vs_human.csv", index=False)
    else:
        typer.echo("(some claims have no final human tag, so the human column is left out)")
    typer.echo(levels.round(3).to_string(index=False))


@app.command(
    "claim-times",
    help="Write where each claim sits in its session recording (session and mm:ss).",
)
def run_claim_times(
    claims: Annotated[Path, typer.Option(help="Path to the claims table.")] = Path(
        "data/interim/claims.csv"
    ),
    segments: Annotated[Path, typer.Option(help="CSV of segments used by cut.")] = Path(
        "data/interim/segments.csv"
    ),
    out: Annotated[Path, typer.Option(help="Path of the output CSV.")] = Path(
        "data/labels/claim_times.csv"
    ),
) -> None:
    table = claim_times(read_table(resolve(claims), "claims"), pd.read_csv(resolve(segments)))
    resolve(out).parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(resolve(out), index=False)
    typer.echo(f"{len(table)} claims written to {resolve(out)}")


@app.command(
    "tag-sheets",
    help="Write one claim-tagging sheet per annotator and a page with the answer keys and code.",
)
def run_tag_sheets(
    annotators: Annotated[str, typer.Option(help="Comma-separated annotator IDs, such as A1,A2.")],
    claims: Annotated[Path, typer.Option(help="Path to the claims table.")] = Path(
        "data/interim/claims.csv"
    ),
    clips: Annotated[Path, typer.Option(help="Path to the clips table.")] = Path(
        "data/interim/clips.csv"
    ),
    keys: Annotated[Path, typer.Option(help="Folder of answer keys.")] = Path("data/keys"),
    code: Annotated[
        Path | None, typer.Option(help="Folder of <program_id>.c files to show the annotators.")
    ] = None,
    out: Annotated[Path, typer.Option(help="Folder for the sheets.")] = Path("data/labels/tagging"),
) -> None:
    sheet = tagging_sheet(
        read_table(resolve(claims), "claims"), read_table(resolve(clips), "clips")
    )
    answer_keys = load_keys(resolve(keys))
    unknown = sorted(set(sheet["program_id"]) - set(answer_keys))
    if unknown:
        raise typer.BadParameter(f"no answer key for programs: {unknown}")
    page = key_sheet(answer_keys, sheet["program_id"].tolist(), resolve(code) if code else None)
    new = new_claims_only(sheet, resolve(out))
    if new.empty:
        typer.echo(f"all {len(sheet)} claims already sit in a sheet; nothing new to tag")
        return
    names = [name.strip() for name in annotators.split(",") if name.strip()]
    written = write_tagging_sheets(new, names, resolve(out))
    (resolve(out) / "keys.md").write_text(page)
    typer.echo(
        f"{len(new)} new claims ({len(sheet) - len(new)} already in sheets);"
        f" wrote {', '.join(p.name for p in written)} and keys.md"
    )


@app.command(
    "collect-tags",
    help="Read the filled sheets, report agreement, write claim_human and a tie-breaker sheet.",
)
def run_collect_tags(
    first: Annotated[str, typer.Option(help="ID of the first annotator.")],
    second: Annotated[str, typer.Option(help="ID of the second annotator.")],
    tiebreaker: Annotated[str, typer.Option(help="ID of the tie-breaking annotator.")],
    folder: Annotated[Path, typer.Option(help="Folder of the filled sheets.")] = Path(
        "data/labels/tagging"
    ),
    out: Annotated[Path, typer.Option(help="Path of the claim_human table.")] = Path(
        "data/labels/claim_human.csv"
    ),
) -> None:
    human, missing = read_tagging_sheets(resolve(folder))
    agreement = pair_agreement(human, first, second)
    typer.echo(" ".join(f"{name}={value:.3f}" for name, value in agreement.items()))
    flagged = sorted(set(missing.loc[missing["missing"], "claim_id"]))
    typer.echo(f"{len(flagged)} claims marked missing_from_key: {flagged}")
    write_table(human, resolve(out), "claim_human")
    _, pending = consensus(human)
    wide = human.pivot(index="claim_id", columns="annotator_id", values="label")
    both = wide[[first, second]].dropna()
    disputed = set(both.index[both[first] != both[second]])
    waiting = disputed - set(sheet_rows(resolve(folder), tiebreaker)["claim_id"])
    if waiting:
        rows = sheet_rows(resolve(folder), first).drop_duplicates("claim_id")
        tie_sheet = rows[rows["claim_id"].isin(waiting)].assign(
            label="", missing_from_key="", note=""
        )
        tie_path = next_sheet_path(resolve(folder), tiebreaker)
        tie_sheet.to_csv(tie_path, index=False)
        typer.echo(f"{len(waiting)} claims need the tie-breaker: wrote {tie_path.name}")
    elif pending:
        typer.echo(f"{len(pending)} claims still need a deciding tag: {pending}")
    else:
        typer.echo(f"every claim has a final tag; wrote {out}")
