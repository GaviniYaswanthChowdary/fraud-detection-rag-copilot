# FinGuard AI — Credit Card Fraud Detection & RAG Investigation Copilot

An internal-analyst-style tool combining tabular fraud detection (XGBoost +
SHAP) with a hybrid RAG investigation copilot, built incrementally phase by
phase.

## Architecture

```mermaid
flowchart LR
    subgraph ML["ML pipeline — Phases 1-3"]
        GEN["Synthetic data generator"] --> TRAIN["XGBoost + LogReg training,<br/>cost-optimized threshold"]
        TRAIN --> SHAP["TreeSHAP explainer"]
    end

    subgraph RAG["RAG pipeline — Phases 4-7"]
        KB["Knowledge base:<br/>50 cases + 9 SOPs"] --> CHUNK["Chunker"]
        CHUNK --> EMBED["BGE embeddings"]
        CHUNK --> BM25[("BM25 index")]
        EMBED --> CHROMA[("ChromaDB")]
        CHROMA --> FUSION["RRF fusion"]
        BM25 --> FUSION
        FUSION --> RERANK["Cross-encoder reranker"]
        RERANK --> COPILOT["Investigation copilot<br/>(grounded, cited, abstains)"]
        COPILOT --> CLAUDEAPI["Claude API"]
    end

    API["FastAPI backend — Phase 8"]
    API --> TRAIN
    API --> SHAP
    API --> COPILOT
    API --> DB[("SQLite:<br/>transactions, alerts,<br/>investigations, notes")]
    FRONTEND["React analyst workspace — Phase 10"] --> API
```

Every arrow above is a real dependency, not aspirational: the FastAPI
layer calls into the trained model, the SHAP explainer, and the hybrid
retriever/copilot directly (`backend/app/api/deps.py`); nothing is stubbed.

## Status

- [x] **Phase 0** — Architecture scaffolding, config loader
- [x] **Phase 1** — Synthetic fraud data generator, time-based split, imbalance/EDA pipeline
- [x] **Phase 2** — Baseline + XGBoost model training, cross-validation, PR-AUC evaluation, cost-based threshold optimization
- [x] **Phase 3** — TreeSHAP global + per-transaction explanation engine
- [x] **Phase 4** — Knowledge base: 50 synthetic fraud cases + 9 bank SOPs, schema-validated
- [x] **Phase 5** — Chunking, BGE embeddings, ChromaDB ingestion
- [x] **Phase 6** — Grounded generation, citation parsing, hallucination guardrails (SOP-009)
- [x] **Phase 7** — Hybrid retrieval (BM25 + dense RRF fusion) + cross-encoder reranking
- [x] **Phase 8** — FastAPI REST app (inference, similar cases, RAG copilot, alerts, investigations, notes)
- [x] **Phase 9** — SQLAlchemy 2.0 persistence layer (SQLite; Postgres is a connection-string change)
- [x] **Phase 10** — React analyst workspace (Vite + TS): risk gauge, SHAP waterfall, similar cases, copilot chat, alerts/investigations
- [x] **Phase 11** — RAG eval (Hit Rate@k, MRR, abstention accuracy, citation groundedness) + combined ML/RAG report
- [x] **Phase 12** — Test suite formalized: unit/integration/regression markers, 95% coverage
- [x] **Phase 13** — Dockerfiles + docker-compose (backend + frontend; SQLite/embedded Chroma, no separate DB container)
- [x] **Phase 14** — Architecture diagram, API reference, accurate project layout

## Setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
copy .env.example .env
```

All dependencies are installed into `.venv`, never system-wide — later
phases add heavier packages (xgboost, shap, chromadb, fastapi, ...) to
`requirements.txt` incrementally rather than all at once.

## Phase 1: generate the dataset

```powershell
python scripts\generate_data.py
python scripts\run_eda.py
```

This writes:

- `data/raw/transactions_raw.parquet` — full synthetic dataset
- `data/processed/{train,val,test}.parquet` — chronological splits
- `data/processed/eda_report.json` — imbalance & feature-separation report

See [backend/app/ml/data_generator.py](backend/app/ml/data_generator.py) for
why the data is synthetic-but-interpretable (not the anonymized Kaggle PCA
dataset), and [backend/app/ml/preprocessing.py](backend/app/ml/preprocessing.py)
for why the split is chronological rather than random-stratified.

## Phase 2: train the models

```powershell
python scripts\train_model.py
```

Trains a cost-sensitive logistic regression baseline and an XGBoost
ensemble on identical features, 5-fold cross-validates both on PR-AUC,
picks the champion by validation PR-AUC, optimizes the decision threshold
by expected dollar cost (fraud amount lost vs. false-positive review cost),
and reports final held-out test performance at that threshold. Writes:

- `models/baseline_logistic_regression.joblib`, `models/xgboost_fraud_model.joblib`
- `data/processed/model_evaluation_report.json`

See [backend/app/ml/models.py](backend/app/ml/models.py) for why
cost-sensitive reweighting is used instead of resampling (SMOTE/undersampling),
and [backend/app/ml/evaluate.py](backend/app/ml/evaluate.py) for why accuracy
is absent from every metric here.

## Phase 3: explain the model's predictions

```powershell
python scripts\explain_predictions.py
```

Uses TreeSHAP on the XGBoost champion to compute global feature importance
plus per-transaction explanations for its most confident correct catches,
its worst false positive, and its worst false negative -- the cases an
analyst actually needs to see. Writes `data/processed/shap_explanations.json`.

**Caveat worth knowing**: `scale_pos_weight` (Phase 2's cost-sensitivity
mechanism) shifts XGBoost's predicted probabilities upward relative to the
true 0.17% base rate -- e.g. the "average transaction" base probability
reads ~77%, not 0.17%. This doesn't affect ranking or the cost-optimized
threshold (both operate on relative score order, tuned empirically on
validation data), but the raw probability number is not a calibrated
"chance of fraud" and shouldn't be read as one. See
[backend/app/ml/explain.py](backend/app/ml/explain.py) for the additivity
and one-hot-grouping details.

## Phase 4: build the knowledge base

```powershell
python scripts\build_knowledge_base.py
```

Generates 50 synthetic fraud investigation case documents (5 categories:
`card_not_present`, `account_takeover`, `velocity_burst`, `travel_fraud`,
`travel_false_positive`) into `data/knowledge_base/cases/`, then validates
them alongside the 9 hand-written bank SOP documents in
`data/knowledge_base/policies/` against a shared schema (`document_id`,
`type`, `category`, `risk_level`, and `outcome` for cases). Writes
`data/knowledge_base/index.json`.

Cases are seeded-template-generated (see
[backend/app/rag/case_generator.py](backend/app/rag/case_generator.py) for
why), policies are hand-written procedural documents (see
[data/knowledge_base/policies/](data/knowledge_base/policies/)) — including
**SOP-009**, which governs the RAG copilot itself (grounded citations
required, mandatory abstention, no autonomous fraud declarations) ahead of
Phase 6 implementing those guardrails.

## Phase 5: chunk, embed, and ingest into ChromaDB

```powershell
python scripts\ingest_knowledge_base.py
```

Splits every knowledge base document on Markdown `##` headers, merges
undersized sections, splits oversized ones into overlapping sentence-aligned
windows, embeds each chunk with `BAAI/bge-small-en-v1.5` (asymmetric
query/passage encoding), and upserts into a persistent ChromaDB collection
at `data/chroma/`. Runs a handful of smoke-test queries against the real
index at the end. See
[backend/app/rag/chunking.py](backend/app/rag/chunking.py) for the chunking
strategy and [backend/app/rag/vector_store.py](backend/app/rag/vector_store.py)
for the store abstraction (Chroma today; a Postgres/pgvector backend could
implement the same interface later without touching ingestion or retrieval code).

**Windows-specific gotcha**: importing `pandas` before `torch` in the same
process breaks torch's native DLL init on this setup. `backend/tests/conftest.py`
forces torch to load first for the test suite; Phase 8's API process (which
will import both the ML and RAG subsystems) will need the same guard.

## Phase 6: ask the investigation copilot a question

```powershell
python scripts\query_copilot.py "how long do we have to issue provisional credit on a dispute"
```

Retrieves relevant chunks, builds a grounded prompt enforcing SOP-009
(citations required, mandatory abstention, no autonomous fraud
declarations), and calls Claude if `ANTHROPIC_API_KEY` is set in `.env`
(otherwise shows retrieval + the prompt that would be sent, so the
grounding pipeline is inspectable without live credentials). Citation
validation (`backend/app/rag/citations.py`) diffs every `[DOC-ID]` the
model cites against what was actually retrieved and flags any fabricated
citation rather than trusting the prompt's instructions blindly.

## Phase 7: hybrid retrieval + reranking

`scripts/query_copilot.py` now retrieves via
[backend/app/rag/hybrid_retrieval.py](backend/app/rag/hybrid_retrieval.py):
dense (BGE/Chroma) and lexical (BM25) rankings are fused with Reciprocal
Rank Fusion, then the fused shortlist is reranked with
`cross-encoder/ms-marco-MiniLM-L-6-v2` for the final top-k.

**A real bug this phase's tests caught**: a document's own body text never
repeats its own ID (SOP-005's text never says "SOP-005"), so a query like
*"What does SOP-005 say about chargebacks?"* couldn't lexically match
SOP-005's own content via BM25 -- only other documents that cite SOP-005.
Fixed by prefixing every chunk with its document ID at chunk time (Phase 5's
[chunking.py](backend/app/rag/chunking.py)), not just its section title.
Re-ingest after pulling this change: `python scripts\ingest_knowledge_base.py`.

## Phase 8-9: run the API

```powershell
python -m uvicorn backend.app.api.main:app --reload
```

Visit `http://localhost:8000/docs` for interactive OpenAPI docs. Endpoints:

| Endpoint | Purpose |
|---|---|
| `POST /predict` | Score a transaction (XGBoost + SHAP), auto-opens a `FraudAlert` if it clears the Phase 2 cost-optimized threshold |
| `GET /similar-cases` | Hybrid-retrieve similar precedent cases for a free-text description |
| `POST /rag/query` | Investigation copilot (grounded, cited, abstains when ungrounded) — returns 503 if `ANTHROPIC_API_KEY` isn't set |
| `GET/PATCH /alerts`, `/alerts/{id}` | Alert list/detail/status transitions |
| `POST/GET /investigations`, `.../close`, `.../notes` | Investigation lifecycle + case notes |

Data persists to SQLite at `data/finguard.db` (`backend/app/db/`); switching
to PostgreSQL is a `DATABASE_URL` change only. On Windows, `main.py` forces
`torch` to import before `pandas` for the same DLL-load-order reason as
Phase 5/7's tests (see `backend/tests/conftest.py`) — this process is the
first to actually import both the ML and RAG subsystems together.

## Phase 10: run the frontend

```powershell
cd frontend
npm install
copy .env.example .env
npm run dev
```

Requires the backend running at the URL in `.env` (`VITE_API_BASE_URL`,
default `http://localhost:8000`). Four views: score a transaction (risk
gauge + hand-rolled SHAP waterfall chart), similar-case comparator, the
grounded investigation copilot chat (citations rendered as grounded/
ungrounded badges), and an alerts + investigation + notes workspace.

`npm run build` type-checks (`tsc -b`) and produces a production bundle —
verified clean. **Not verified**: interactive browser QA (click-through
testing) — no browser tooling is available in this environment, so the
above is dev-server-serves-the-shell plus a clean build, not a substitute
for actually clicking through the four views yourself before considering
Phase 10 done.

## Phase 11: evaluate retrieval + grounding

```powershell
python scripts\run_rag_eval.py
```

Runs [backend/app/eval/rag_eval.py](backend/app/eval/rag_eval.py) against
the real ingested KB and the Phase 7 hybrid retriever: Hit Rate@5, MRR, and
mean precision@5 on a 13-query hand-labeled set (fixed SOP IDs for
policy queries, categories for case queries, so the eval set doesn't
depend on generator-assigned case IDs); retrieval-side abstention accuracy
on 8 in-/out-of-scope queries (fully automated -- no LLM call needed,
since the copilot abstains whenever retrieval returns nothing); and
copilot citation-groundedness, using the live Claude API if
`ANTHROPIC_API_KEY` is set, else a scripted `FakeLLMClient` so the harness
still runs end-to-end. Writes `data/processed/rag_eval_report.json`,
combined with a summary of the Phase 2 ML metrics.

**Current numbers** (this KB, this retriever config): Hit Rate@5 = 92.3%,
MRR = 92.3%, mean precision@5 = 78.5%, retrieval abstention accuracy =
100%.

## Phase 12: test suite

```powershell
python -m pytest                                    # full suite: 165 tests
python -m pytest -m "not integration"                # fast unit-only path: 140 tests, ~19s
python -m pytest --cov=backend/app --cov-report=term-missing   # coverage: 95% (1556 stmts)
```

Tests are organized by marker, not just by feature:
- **unit** (default, unmarked): fast, no real model/network dependency.
- **`integration`**: exercises real heavy dependencies -- the BGE embedder,
  cross-encoder reranker, or the full FastAPI app against real trained
  artifacts. Slower; run explicitly or via the full suite.
- **`regression`** ([test_grounding_regression.py](backend/tests/test_grounding_regression.py)):
  locks in SOP-009's specific guarantees (exact abstention phrase, no
  autonomous fraud declarations, fabricated citations surfaced not
  hidden, citation regex strictness) as named, auditable tests -- distinct
  from the feature-level copilot tests, so a prompt edit that silently
  weakens a guardrail fails a specifically-named test, not just "some
  copilot test."

## Phase 13: run with Docker

```powershell
copy .env.example .env
docker compose up -d --build
docker compose run --rm backend python scripts/bootstrap_all.py
docker compose restart backend
```

Backend on `http://localhost:8000`, frontend on `http://localhost:5173`.
Two services only -- no separate database container, since Phase 9 uses
SQLite (persisted in the `finguard-data` volume) and ChromaDB runs
embedded in the backend process rather than as a server; see
[docker-compose.yml](docker-compose.yml) for the PostgreSQL upgrade note.
Generated artifacts (trained models, the vector index, case documents)
live in named volumes, not baked into the image -- run
`scripts/bootstrap_all.py` once after the first build to populate them.

**Not verified**: no Docker daemon is available in this development
environment, so the Dockerfiles and compose config are validated by
YAML/structure review and by the fact that `scripts/bootstrap_all.py` (what
`docker compose run backend` executes) runs cleanly outside a container --
not by an actual `docker compose up` / image build. Treat this phase as
authored-but-unverified until you build it yourself.

## API reference

Full interactive reference: `http://localhost:8000/docs` (Swagger UI, auto-generated
from the Pydantic schemas in `backend/app/api/schemas.py`) or `/redoc`.
Endpoint summary is in the [Phase 8-9 section](#phase-8-9-run-the-api) above.

## Project layout

```
backend/
  app/
    core/        # config.py, logging_config.py                         (Phase 0)
    ml/          # data_generator, preprocessing, features, models,
                 # evaluate, explain                                    (Phase 1-3)
    rag/         # knowledge_base, case_generator, chunking, embeddings,
                 # vector_store, ingest, bm25_search, hybrid_retrieval,
                 # llm_client, prompting, citations, copilot            (Phase 4-7)
    api/         # main.py, deps.py, schemas.py, feature_builder.py,
                 #   routers/ (inference, cases, copilot, alerts,
                 #             investigations)                          (Phase 8)
    db/          # models.py, session.py, repositories.py               (Phase 9)
    eval/        # rag_eval.py                                          (Phase 11)
  tests/         # 165 tests: unit + integration + regression markers   (Phase 12)
frontend/        # Vite + React + TS analyst workspace                  (Phase 10)
  src/components/  # RiskGauge, ShapWaterfall, TransactionForm,
                    # SimilarCases, CopilotChat, AlertsWorkspace
scripts/         # one CLI entry point per phase + bootstrap_all.py
data/
  raw/, processed/            # Phase 1 dataset + reports
  knowledge_base/             # cases/ (generated), policies/ (hand-written), index.json
  chroma/                     # persistent vector index                 (Phase 5)
  finguard.db                 # SQLite                                  (Phase 9)
models/            # trained joblib artifacts                           (Phase 2)
Dockerfile, docker-compose.yml, frontend/Dockerfile                     (Phase 13)
```
