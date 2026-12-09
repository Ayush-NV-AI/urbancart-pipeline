# UrbanCart pipeline

A small, tested, config-driven data pipeline from the V7 Data Engineering Python module.

| Path | What |
|---|---|
| `src/urbancart/transforms.py` | pure cleaning functions (phone, region, money, store → region) |
| `src/urbancart/pipeline.py` | topological sort + a config-driven runner (`pipeline.json` says what to run) |
| `pipeline.json` | the tasks and their `depends_on` |
| `data/sample/` | a small sample of the UrbanCart order and product files |
| `tests/` | pytest unit tests and an end-to-end test |
| `.github/workflows/ci.yml` | GitHub Actions: tests on every pull request |
| `azure-pipelines.yml` | Azure Pipelines: build/test → Dev → Prod (with approvals) |
| `adf/azure-pipelines-adf.yml` | reference: deploying an Azure Data Factory ARM template |

## Run it locally
```bash
pip install -r requirements.txt
python -m pytest -q
PYTHONPATH=src python -m urbancart.pipeline pipeline.json      # Windows PowerShell: $env:PYTHONPATH="src"; python -m urbancart.pipeline pipeline.json
```

## The team rule
Nobody pushes to `main`. Make a branch, open a pull request, let CI go green, get a review, then merge.
