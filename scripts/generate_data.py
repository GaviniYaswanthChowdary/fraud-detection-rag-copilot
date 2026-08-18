"""CLI: generate the synthetic fraud dataset, split it chronologically, and
write both the raw and processed parquet files plus an EDA/imbalance report.

Usage
-----
    python scripts/generate_data.py
    python scripts/generate_data.py --n-transactions 500000 --fraud-rate 0.002
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from backend.app.core.config import get_settings
from backend.app.core.logging_config import configure_logging, get_logger
from backend.app.ml.data_generator import GenerationConfig, FraudDataGenerator
from backend.app.ml.preprocessing import (
    build_eda_report,
    load_raw_data,
    save_eda_report,
    save_splits,
    time_based_split,
)

logger = get_logger(__name__)


def parse_args() -> argparse.Namespace:
    settings = get_settings()
    parser = argparse.ArgumentParser(description="Generate the FinGuard AI synthetic fraud dataset")
    parser.add_argument("--n-transactions", type=int, default=settings.n_transactions)
    parser.add_argument("--fraud-rate", type=float, default=settings.fraud_rate)
    parser.add_argument("--seed", type=int, default=settings.random_seed)
    parser.add_argument("--train-frac", type=float, default=settings.train_frac)
    parser.add_argument("--val-frac", type=float, default=settings.val_frac)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    settings = get_settings()
    configure_logging(settings.log_level)
    settings.ensure_data_dirs()

    logger.info(
        "Generating %d transactions at fraud_rate=%.4f (seed=%d)",
        args.n_transactions,
        args.fraud_rate,
        args.seed,
    )
    config = GenerationConfig(n_transactions=args.n_transactions, fraud_rate=args.fraud_rate, seed=args.seed)
    df = FraudDataGenerator(config).generate()

    df.to_parquet(settings.raw_transactions_path, index=False)
    logger.info("Wrote raw dataset -> %s (%d rows)", settings.raw_transactions_path, len(df))

    df = load_raw_data(settings.raw_transactions_path)
    train_df, val_df, test_df = time_based_split(df, train_frac=args.train_frac, val_frac=args.val_frac)

    save_splits(
        train_df,
        val_df,
        test_df,
        settings.train_path,
        settings.val_path,
        settings.test_path,
    )
    logger.info(
        "Wrote splits -> train=%d val=%d test=%d",
        len(train_df),
        len(val_df),
        len(test_df),
    )

    report = build_eda_report(train_df, val_df, test_df)
    save_eda_report(report, settings.eda_report_path)
    logger.info("Wrote EDA report -> %s", settings.eda_report_path)

    overall = report["overall_imbalance"]
    logger.info(
        "Overall: %d transactions, %d fraud (%.4f%%), imbalance ratio %s:1",
        overall["n_transactions"],
        overall["n_fraud"],
        overall["fraud_rate"] * 100,
        overall["imbalance_ratio_legit_to_fraud"],
    )


if __name__ == "__main__":
    main()
