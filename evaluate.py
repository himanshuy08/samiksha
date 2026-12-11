"""Compare extracted.csv with my hand labels: accuracy per field + mistakes."""
import pandas as pd
import matplotlib
matplotlib.use("Agg")  # draw to a file, no window needed
import matplotlib.pyplot as plt
from config import (LABELS_CSV, EXTRACTED_CSV, MISTAKES_CSV, ACCURACY_CSV,
                    ACCURACY_PNG, SCORED_FIELDS)


def load(path):
    # Read everything as text so phone numbers keep their digits; blank = null
    df = pd.read_csv(path, dtype=str).fillna("").set_index("call_id")
    return df.apply(lambda col: col.str.strip().str.lower())  # "Book" == "book"


def find_mistakes(labels, correct, pred):
    rows = []
    for field in SCORED_FIELDS:
        for call_id in labels.index[~correct[field]]:
            rows.append({"call_id": call_id, "field": field,
                         "expected": labels.at[call_id, field],
                         "got": pred.at[call_id, field]})
    return pd.DataFrame(rows, columns=["call_id", "field", "expected", "got"])


def draw_chart(accuracy):
    ax = accuracy.sort_values().plot.barh(color="#4c78a8", figsize=(7, 5))
    ax.set_xlim(0, 100)
    ax.set_xlabel("Accuracy (%)")
    ax.set_title("Samiksha: accuracy per field")
    for bar in ax.patches:  # write the number at the end of each bar
        ax.text(bar.get_width() + 1, bar.get_y() + 0.2, f"{bar.get_width():.0f}")
    plt.tight_layout()
    plt.savefig(ACCURACY_PNG)


if __name__ == "__main__":
    labels, pred = load(LABELS_CSV), load(EXTRACTED_CSV)

    # A row with every field blank means "not labelled yet", so skip it
    labels = labels[labels[SCORED_FIELDS].ne("").any(axis=1)]
    if labels.empty:
        raise SystemExit("No labelled calls yet. Fill in data/labels.csv first.")

    pred = pred.reindex(labels.index).fillna("")  # call missing from output = all null
    correct = labels[SCORED_FIELDS] == pred[SCORED_FIELDS]
    accuracy = (correct.mean() * 100).round(1)

    accuracy.rename("accuracy").to_csv(ACCURACY_CSV, index_label="field")
    find_mistakes(labels, correct, pred).to_csv(MISTAKES_CSV, index=False)
    draw_chart(accuracy)

    print(f"Scored {len(labels)} labelled calls\n")
    print(accuracy.to_string())
    print(f"\nSaved {ACCURACY_CSV}, {ACCURACY_PNG}, {MISTAKES_CSV}")
