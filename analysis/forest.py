from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, cohen_kappa_score
from uc_language import config
from uc_language.annotation import consensus
from uc_language.nli import CachedScorer, load_keys, pair_scores, tfidf_support_scores

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "experiments" / "2026-12-10-learned-combination"
SEEDS = range(10)


def no_model():
    raise RuntimeError("an NLI score is missing from the cache; run uc-language nli first")


def features(claims: pd.DataFrame, keys) -> pd.DataFrame:
    scorer = CachedScorer(no_model, ROOT / "data" / "interim" / "nli_scores.json", config.NLI_MODEL)
    tfidf = {}
    for program_id, group in claims.groupby("program_id"):
        sims = tfidf_support_scores(group["text"].tolist(), keys[program_id].facts)
        tfidf.update(zip(group["claim_id"], sims, strict=True))
    rows = []
    for row in claims.itertuples():
        key = keys[row.program_id]
        scores = pair_scores(scorer, row.text, key.facts, key.not_in_code)
        facts = [s for s in scores if not s.from_not_in_code]
        negatives = [s for s in scores if s.from_not_in_code]
        rows.append(
            {
                "entail_max": max(s.p_entail for s in facts),
                "entail_mean": float(np.mean([s.p_entail for s in facts])),
                "contra_max": max(s.p_contra for s in facts),
                "neutral_max": max(s.p_neutral for s in facts),
                "not_in_code_contra": max((s.p_contra for s in negatives), default=0.0),
                "tfidf": tfidf[row.claim_id],
                "words": len(row.text.split()),
            }
        )
    return pd.DataFrame(rows)


def held_out(x: pd.DataFrame, y: np.ndarray, groups: np.ndarray, seed: int) -> np.ndarray:
    predicted = np.empty(len(y), dtype=y.dtype)
    for group in np.unique(groups):
        test = groups == group
        model = RandomForestClassifier(
            n_estimators=300, min_samples_leaf=5, class_weight="balanced", random_state=seed
        )
        model.fit(x[~test], y[~test])
        predicted[test] = model.predict(x[test])
    return predicted


def robustness(x: pd.DataFrame, supported: np.ndarray, people: np.ndarray, programs: np.ndarray):
    without_length = [column for column in x.columns if column != "words"]
    rows = []
    for split, groups in (("person", people), ("program", programs)):
        for inputs, columns in (("all", list(x.columns)), ("without_length", without_length)):
            kappas = [
                cohen_kappa_score(supported, held_out(x[columns], supported, groups, seed))
                for seed in SEEDS
            ]
            rows.append(
                {
                    "held_out_by": split,
                    "inputs": inputs,
                    "binary_kappa_mean": float(np.mean(kappas)),
                    "binary_kappa_min": float(np.min(kappas)),
                    "binary_kappa_max": float(np.max(kappas)),
                }
            )
    table = pd.DataFrame(rows)
    table.to_csv(OUT / "robustness.csv", index=False)
    print(table.round(3).to_string(index=False))


def main() -> None:
    clips = pd.read_csv(ROOT / "data/interim/clips.csv")[["clip_id", "program_id"]]
    claims = pd.read_csv(ROOT / "data/interim/claims.csv").merge(clips, on="clip_id")
    final, _ = consensus(pd.read_csv(ROOT / "data/labels/claim_human.csv", dtype=str))
    truth = final.set_index("claim_id")["label"]
    claims = claims[claims["claim_id"].isin(truth.index)].reset_index(drop=True)
    x = features(claims, load_keys(ROOT / "data/keys"))
    y = truth.loc[claims["claim_id"]].to_numpy()
    supported = y == "supported"
    groups = claims["clip_id"].str[:3].to_numpy()

    runs = []
    for seed in SEEDS:
        three = held_out(x, y, groups, seed)
        binary = held_out(x, supported, groups, seed).astype(bool)
        runs.append(
            {
                "seed": seed,
                "accuracy": accuracy_score(y, three),
                "kappa": cohen_kappa_score(y, three),
                "binary_accuracy": accuracy_score(supported, binary),
                "binary_kappa": cohen_kappa_score(supported, binary),
                "false_unsupported_rate": float(np.mean(~binary[supported])),
            }
        )
        if seed == 0:
            per_clip = (
                claims.assign(u_human=~supported, u_forest=~binary)
                .groupby(["clip_id", "program_id"])[["u_human", "u_forest"]]
                .mean()
                .reset_index()
            )
    runs = pd.DataFrame(runs)
    runs.to_csv(OUT / "metrics_by_seed.csv", index=False)
    robustness(x, supported, groups, claims["program_id"].to_numpy())
    per_clip.to_csv(OUT / "unsupported_forest.csv", index=False)
    print(runs.drop(columns="seed").agg(["mean", "min", "max"]).round(3).to_string())
    print(per_clip.round(3).to_string(index=False))
    print(per_clip.groupby("program_id")[["u_human", "u_forest"]].mean().round(3))
    print("correlation with human U:", round(per_clip["u_human"].corr(per_clip["u_forest"]), 2))


if __name__ == "__main__":
    main()
