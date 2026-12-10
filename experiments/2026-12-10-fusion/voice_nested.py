"""Post hoc: can a different voice model beat the audio team's ridge without peeking?

Nested leave-one-participant-out on the audio team's segment features: for each held-out
participant, the model and feature set are chosen by an inner leave-one-out over the other
four only. Run from the repo root after the voice notebook has written its reports.
"""

import itertools
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import roc_auc_score

warnings.filterwarnings("ignore")
REPORTS = Path("audiosys/reports_audioclips")
OUT = Path(__file__).parent
ID = ["participant", "round", "clip_id", "segment", "t_start", "t_end"]

segments = pd.read_csv(REPORTS / "segment_features.csv")
features = [c for c in segments.columns if c not in ID]
z = (
    segments[features]
    .groupby(segments["participant"])
    .transform(lambda c: (c - c.mean()) / c.std() if c.std() > 0 else c * 0)
)
z = z.fillna(0)
y = (segments["round"] == "easy").astype(int).to_numpy()
people = segments["participant"].to_numpy()

acoustic = [c for c in features if not c.startswith(("arousal", "dominance", "valence"))]
emotion = [c for c in features if c.startswith(("arousal", "dominance", "valence"))]
pitch = [c for c in features if c.startswith("pitch")]
SETS = {"all": features, "acoustic": acoustic, "emotion": emotion, "pitch+emotion": pitch + emotion}
MODELS = {f"ridge a={a}": (lambda a=a: Ridge(alpha=a)) for a in (0.1, 1, 10, 100)}
MODELS |= {
    f"logistic C={c}": (lambda c=c: LogisticRegression(C=c, max_iter=2000)) for c in (0.01, 0.1, 1)
}
CANDIDATES = list(itertools.product(SETS, MODELS))


def fit_predict(name, columns, train, test):
    model = MODELS[name]().fit(z.loc[train, columns], y[train])
    if hasattr(model, "predict_proba"):
        return model.predict_proba(z.loc[test, columns])[:, 1]
    return np.clip(model.predict(z.loc[test, columns]), 0, 1)


def inner_auc(candidate, train_people):
    set_name, model_name = candidate
    scores = []
    for held in train_people:
        test = people == held
        train = np.isin(people, train_people) & ~test
        pred = fit_predict(model_name, SETS[set_name], train, test)
        scores.append(roc_auc_score(y[test], pred))
    return np.mean(scores)


predicted = np.zeros(len(y))
chosen = {}
for held in np.unique(people):
    others = [p for p in np.unique(people) if p != held]
    best = max(CANDIDATES, key=lambda c: inner_auc(c, others))
    chosen[held] = best
    test = people == held
    predicted[test] = fit_predict(best[1], SETS[best[0]], ~test, test)

theirs = pd.read_csv(REPORTS / "lopo_segment_predictions.csv")
theirs = segments[["participant", "round", "segment"]].merge(
    theirs, on=["participant", "round", "segment"]
)


def summary(name, pred):
    clips = segments.assign(pred=pred).groupby(["participant", "round"])["pred"].mean().unstack()
    label = {"easy": 1.0, "hard": 0.0}
    mae = np.mean([abs(clips.loc[p, r] - label[r]) for p in clips.index for r in label])
    return {
        "model": name,
        "segment_auc": roc_auc_score(y, pred),
        "clip_mae": mae,
        "easy_above_hard": int((clips["easy"] > clips["hard"]).sum()),
    }


table = pd.DataFrame(
    [
        summary("audio team ridge (all features)", theirs["predicted"].to_numpy()),
        summary("nested choice", predicted),
    ]
)
table.to_csv(OUT / "voice_nested.csv", index=False)
print(table.round(3).to_string(index=False))
for held, choice in chosen.items():
    print(f"  {held}: {choice[0]}, {choice[1]}")
