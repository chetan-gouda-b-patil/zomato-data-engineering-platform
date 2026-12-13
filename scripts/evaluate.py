"""Evaluate AI sentiment and topic classification."""

from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]

THRESHOLD = 0.80


def main():

    gold = pd.read_csv(ROOT / "evaluation.csv")
    pred = pd.read_csv(ROOT / "predictions.csv")

    if gold.empty:
        raise SystemExit("Evaluation dataset is empty")

    joined = gold.merge(
        pred,
        on="review_id",
        how="left",
        validate="one_to_one"
    )

    print("Evaluation records:", len(joined))

    failed = False

    for label in ("sentiment", "topic"):

        actual = (
            "sentiment_label"
            if label == "sentiment"
            else "topic"
        )

        expected = "expected_" + label

        correct = (
            joined[expected].notna()
            & joined[actual].notna()
            & (joined[expected] == joined[actual])
        )

        score = correct.mean()

        print(
            f"{label.capitalize()} accuracy: "
            f"{score:.2%}"
        )

        if score < THRESHOLD:
            failed = True

    if failed:
        raise SystemExit("Evaluation gate failed")

    print("Evaluation gate passed")


if __name__ == "__main__":
    main()