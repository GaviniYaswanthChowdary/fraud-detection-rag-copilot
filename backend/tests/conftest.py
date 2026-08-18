"""Windows import-order workaround, applied before any test module loads.

On this Windows setup, `import pandas` before `import torch` in the same
process leaves a DLL state that breaks torch's native library
initialization (`OSError: [WinError 1114] ... loading c10.dll`);
importing torch first avoids it entirely (reproduced with a minimal
`python -c "import pandas; import torch"` vs. the reverse order). Pytest
collects every test module into one process, and `backend/tests` mixes
pandas-only Phase 1-3 tests with the Phase 5 RAG tests that import torch
via sentence-transformers, so without this fix the DLL conflict is
collection-order-dependent. This has no effect outside the test process;
Phase 8's API process will need the same guard once it imports both the
ML (pandas/xgboost) and RAG (sentence-transformers/torch) subsystems.
"""

import sys

if sys.platform == "win32":
    try:
        import torch  # noqa: F401
    except ImportError:
        pass
