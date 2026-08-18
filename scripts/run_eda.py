"""CLI: pretty-print the class-imbalance and EDA report for the processed splits.

Run `python scripts/generate_data.py` first to produce the processed data
and `data/processed/eda_report.json`. This script just reads/reformats it
for the terminal so it's easy to eyeball without opening the JSON file.

Usage
-----
    python scripts/run_eda.py
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from backend.app.core.config import get_settings


def _print_imbalance(label: str, stats: dict) -> None:
    print(f"\n{label}")
    print("-" * len(label))
    print(f"  transactions : {stats['n_transactions']:,}")
    print(f"  fraud        : {stats['n_fraud']:,}")
    print(f"  legit        : {stats['n_legit']:,}")
    print(f"  fraud rate   : {stats['fraud_rate'] * 100:.4f}%")
    print(f"  imbalance    : {stats['imbalance_ratio_legit_to_fraud']}:1 (legit:fraud)")
    print(f"  majority-class accuracy (i.e. accuracy of always predicting 'legit'): {stats['majority_class_accuracy'] * 100:.4f}%")


def main() -> None:
    settings = get_settings()
    if not settings.eda_report_path.exists():
        raise FileNotFoundError(
            f"No EDA report at {settings.eda_report_path}. Run `python scripts/generate_data.py` first."
        )

    with open(settings.eda_report_path, "r", encoding="utf-8") as f:
        report = json.load(f)

    print("=" * 60)
    print("FinGuard AI — Phase 1 EDA & Class Imbalance Report")
    print("=" * 60)

    sizes = report["split_sizes"]
    print(f"\nSplit sizes: train={sizes['train']:,}  val={sizes['val']:,}  test={sizes['test']:,}  total={sizes['total']:,}")

    for label, key in [
        ("Overall", "overall_imbalance"),
        ("Train split", "train_imbalance"),
        ("Validation split", "val_imbalance"),
        ("Test split", "test_imbalance"),
    ]:
        _print_imbalance(label, report[key])

    print("\nFraud type breakdown (all splits combined)")
    print("-" * 44)
    for fraud_type, count in report["fraud_type_breakdown"].items():
        print(f"  {fraud_type:<20s} {count:>8,}")

    print("\nNumeric feature summary (legit mean/median vs fraud mean/median)")
    print("-" * 66)
    for feature, stats in report["numeric_feature_summary"].items():
        print(
            f"  {feature:<26s} legit: {stats['legit_mean']:>10.2f} / {stats['legit_median']:>10.2f}"
            f"   fraud: {stats['fraud_mean']:>10.2f} / {stats['fraud_median']:>10.2f}"
        )

    print("\nTime ranges")
    print("-" * 11)
    for split, rng in report["time_ranges"].items():
        print(f"  {split:<6s}: {rng}")


if __name__ == "__main__":
    main()
