"""Centralized configuration for FinGuard AI.

Loads settings from environment variables / a .env file at the project root,
with typed defaults so every subsystem (data generation, ML training, RAG,
API, DB) reads configuration from a single validated source instead of
scattering `os.environ` calls throughout the codebase.
"""

from functools import lru_cache
from pathlib import Path
from typing import Optional

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# backend/app/core/config.py -> parents[3] is the project root
BASE_DIR: Path = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    """Typed application settings.

    Values are resolved in this precedence order (highest first):
    explicit constructor args > environment variables > `.env` file > field
    defaults declared below.
    """

    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / ".env"),
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # --- App ---
    app_name: str = "FinGuard AI"
    environment: str = Field(default="development")
    log_level: str = Field(default="INFO")

    # --- Reproducibility ---
    random_seed: int = 42

    # --- Synthetic fraud data generation (Phase 1) ---
    n_transactions: int = Field(default=250_000, gt=0)
    fraud_rate: float = Field(default=0.0017, gt=0.0, lt=1.0)
    train_frac: float = Field(default=0.70, gt=0.0, lt=1.0)
    val_frac: float = Field(default=0.15, gt=0.0, lt=1.0)
    # test_frac is derived as 1 - train_frac - val_frac

    # --- Model training & evaluation (Phase 2) ---
    cv_folds: int = Field(default=5, gt=1)
    cost_per_false_positive: float = Field(
        default=5.0, gt=0.0, description="Investigation/friction cost charged per false-positive alert"
    )

    # --- RAG ingestion: chunking & embeddings (Phase 5) ---
    embedding_model_name: str = "BAAI/bge-small-en-v1.5"
    chunk_max_chars: int = Field(default=900, gt=0)
    chunk_min_chars: int = Field(default=150, gt=0)
    chunk_overlap_chars: int = Field(default=120, ge=0)
    chroma_collection_name: str = "finguard_knowledge_base"

    # --- Hybrid retrieval & reranking (Phase 7) ---
    reranker_model_name: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"
    hybrid_fusion_candidates: int = Field(default=20, gt=0)
    rrf_k: int = Field(default=60, gt=0)

    # --- Paths ---
    data_dir: Path = BASE_DIR / "data"

    # --- Database (used from Phase 9 onward) ---
    database_url: str = "sqlite:///./data/finguard.db"

    # --- LLM providers (used from Phase 6 onward) ---
    openai_api_key: Optional[str] = None
    anthropic_api_key: Optional[str] = None

    @field_validator("val_frac")
    @classmethod
    def _check_split_fractions(cls, val_frac: float, info) -> float:
        train_frac = info.data.get("train_frac", 0.70)
        if train_frac + val_frac >= 1.0:
            raise ValueError(
                f"train_frac ({train_frac}) + val_frac ({val_frac}) must be < 1.0 "
                "to leave room for the test split"
            )
        return val_frac

    @property
    def test_frac(self) -> float:
        return round(1.0 - self.train_frac - self.val_frac, 10)

    @property
    def raw_data_dir(self) -> Path:
        return self.data_dir / "raw"

    @property
    def processed_data_dir(self) -> Path:
        return self.data_dir / "processed"

    @property
    def raw_transactions_path(self) -> Path:
        return self.raw_data_dir / "transactions_raw.parquet"

    @property
    def train_path(self) -> Path:
        return self.processed_data_dir / "train.parquet"

    @property
    def val_path(self) -> Path:
        return self.processed_data_dir / "val.parquet"

    @property
    def test_path(self) -> Path:
        return self.processed_data_dir / "test.parquet"

    @property
    def eda_report_path(self) -> Path:
        return self.processed_data_dir / "eda_report.json"

    @property
    def models_dir(self) -> Path:
        return BASE_DIR / "models"

    @property
    def baseline_model_path(self) -> Path:
        return self.models_dir / "baseline_logistic_regression.joblib"

    @property
    def ensemble_model_path(self) -> Path:
        return self.models_dir / "xgboost_fraud_model.joblib"

    @property
    def model_evaluation_report_path(self) -> Path:
        return self.processed_data_dir / "model_evaluation_report.json"

    # --- Knowledge base (Phase 4) ---
    @property
    def knowledge_base_dir(self) -> Path:
        return self.data_dir / "knowledge_base"

    @property
    def kb_cases_dir(self) -> Path:
        return self.knowledge_base_dir / "cases"

    @property
    def kb_policies_dir(self) -> Path:
        return self.knowledge_base_dir / "policies"

    @property
    def kb_index_path(self) -> Path:
        return self.knowledge_base_dir / "index.json"

    @property
    def chroma_persist_dir(self) -> Path:
        return self.data_dir / "chroma"

    def ensure_data_dirs(self) -> None:
        """Create the raw/processed/models/knowledge_base directories if they don't exist yet."""
        self.raw_data_dir.mkdir(parents=True, exist_ok=True)
        self.processed_data_dir.mkdir(parents=True, exist_ok=True)
        self.models_dir.mkdir(parents=True, exist_ok=True)
        self.kb_cases_dir.mkdir(parents=True, exist_ok=True)
        self.kb_policies_dir.mkdir(parents=True, exist_ok=True)


@lru_cache
def get_settings() -> Settings:
    """Return a cached Settings instance (loaded once per process)."""
    return Settings()
