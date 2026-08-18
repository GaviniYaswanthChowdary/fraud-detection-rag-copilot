"""CLI: run the full FinGuard AI pipeline end-to-end, in dependency order.

Useful for a fresh clone or a fresh Docker container: generates the
synthetic transaction dataset, trains and evaluates the models, generates
+ validates the knowledge base, and ingests it into ChromaDB -- everything
scripts/train_model.py through scripts/ingest_knowledge_base.py need.

Skips SHAP example generation and the RAG eval report by default (both
read the artifacts this script produces, but aren't required for the API
to run) -- pass --full to run those too.

Usage
-----
    python scripts/bootstrap_all.py
    python scripts/bootstrap_all.py --full
"""

import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

# Windows-only import-order workaround (see backend/tests/conftest.py and
# backend/app/api/main.py for the full explanation): this script imports
# both pandas (Phase 1/2 steps) and torch (Phase 5/7 steps via
# sentence-transformers) in one process. Importing torch first avoids the
# DLL init conflict. No-op on non-Windows platforms.
if sys.platform == "win32":
    try:
        import torch  # noqa: F401
    except ImportError:
        pass

from backend.app.core.logging_config import configure_logging, get_logger
from backend.app.core.config import get_settings

logger = get_logger(__name__)


def _run_step(name: str, fn) -> None:
    logger.info("=== %s ===", name)
    start = time.time()
    fn()
    logger.info("=== %s done in %.1fs ===", name, time.time() - start)


def main() -> None:
    parser = argparse.ArgumentParser(description="Bootstrap the full FinGuard AI pipeline")
    parser.add_argument("--full", action="store_true", help="also run SHAP examples + RAG eval report")
    args = parser.parse_args()

    configure_logging(get_settings().log_level)

    import scripts.generate_data as generate_data
    import scripts.train_model as train_model
    import scripts.build_knowledge_base as build_knowledge_base
    import scripts.ingest_knowledge_base as ingest_knowledge_base

    _run_step("Phase 1: generate synthetic transaction dataset", generate_data.main)
    _run_step("Phase 2: train + evaluate fraud models", train_model.main)
    _run_step("Phase 4: generate + validate knowledge base", build_knowledge_base.main)
    _run_step("Phase 5/7: chunk, embed, ingest into ChromaDB", ingest_knowledge_base.main)

    if args.full:
        import scripts.explain_predictions as explain_predictions
        import scripts.run_rag_eval as run_rag_eval

        _run_step("Phase 3: SHAP explanations", explain_predictions.main)
        _run_step("Phase 11: RAG evaluation report", run_rag_eval.main)

    logger.info("Bootstrap complete. Start the API with: python -m uvicorn backend.app.api.main:app --reload")


if __name__ == "__main__":
    main()
