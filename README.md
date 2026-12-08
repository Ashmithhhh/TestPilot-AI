# TestPilot AI — Intelligent UI Testing & Bug Detection Platform

TestPilot AI is a modular QA automation, defect classification, regression analytics, and AI-assisted failure triage platform built in Python with Selenium WebDriver, Pytest, SQLite, Plotly, and Streamlit.

---

## Problem Statement

Manual regression testing slows release cycles, while raw test runner outputs rarely separate confirmed application defects from flaky timing issues, environment errors, or selector drift. QA teams need an internal engineering platform that:

1. Executes maintainable Page Object Model (POM) browser suites across target environments.
2. Automatically captures visual screenshot evidence and execution logs on failure.
3. Classifies failures into structured bug reports with severity, priority, and triage status.
4. Tracks historical runs to detect regressions (`newly failing` vs. `fixed` tests).
5. Provides actionable, advisory root-cause diagnostics without requiring paid LLM keys.

---

## Key Features

- **Selenium Automation Engine**: Chrome WebDriver lifecycle managed via Selenium Manager with headless/headed support, configurable timeouts, explicit waits, and stale-element/intercept recovery.
- **Safety & Target Allowlist**: URL validation restricts execution to explicitly authorized hostnames (`TESTPILOT_ALLOWED_DOMAINS`).
- **34 Automated Tests (SauceDemo)**: Positive, negative, and boundary test cases across Login, Inventory, Cart, Checkout, and UI Validation.
- **Bug Detection & Classification Engine**: Distinguishes `Functional Bug`, `UI Bug`, `Navigation Bug`, `Validation Bug`, `Timeout Error`, and `Automation/Infrastructure Error` with Severity (`Critical`–`Low`), Priority (`P0`–`P3`), and triage status (`Confirmed App Defect` vs. `Needs Triage` vs. `Automation/Environment Error`).
- **Screenshot & Evidence Engine**: Automatically captures timestamped PNG failure screenshots (even on fixture setup failures) linked to test IDs and Bug IDs.
- **Regression & Historical Storage**: SQLite persistence (`data/testpilot_history.db`) tracks every run, test result, defect, and run-to-run regression diff.
- **AI-Assisted Failure Analysis**: Deterministic rule-based failure clustering and debugging checklists with optional OpenAI-compatible/Ollama LLM enrichment. Every AI output is explicitly labeled advisory.
- **Dark Navy Streamlit Dashboard**: Six interactive modules — Overview, Execution Analytics, Bug Intelligence, Regression Analysis, Test Management, and Reports (HTML, JSON, CSV).

---

## System Architecture

```mermaid
flowchart TB
    UI["Streamlit QA Dashboard (app/dashboard.py)"] --> EM["ExecutionManager (automation/execution_manager.py)"]
    CLI["CLI Runner (run_suite.py)"] --> EM
    EM --> TD["Test Discovery (automation/test_discovery.py)"]
    EM --> PR["PytestRunner (automation/test_runner.py)"]
    PR --> DF["DriverFactory (automation/driver_factory.py)"]
    PR --> POM["Page Objects (pages/*.py) & Pytest Suites (tests/*.py)"]
    POM --> SS["Screenshot & Logger (utils/screenshot.py, utils/logger.py)"]
    EM --> BD["BugDetector & Classifier (bug_engine/*.py)"]
    BD --> AI["AIAnalyzer & Optional LLM (ai_analysis/*.py)"]
    EM --> RG["ReportGenerator (HTML / JSON / CSV)"]
    EM --> DB["HistoryStorage (SQLite: data/testpilot_history.db)"]
    DB --> AN["Metrics & Regression Trends (analytics/metrics.py, trends.py)"]
    AN --> UI
```

### Project Layout

```text
TestPilot-AI/
├── app/
│   ├── dashboard.py              # Main Streamlit dashboard entry point
│   ├── components/               # Modular views (Overview, Analytics, Bug Intel, Regression, Test Mgmt, Reports)
│   └── styles/theme.css          # Dark navy & blue/purple accent theme
├── automation/
│   ├── driver_factory.py         # ChromeOptions & Selenium Manager WebDriver factory
│   ├── test_discovery.py         # Dynamic pytest test & module discovery
│   ├── test_runner.py            # Subprocess pytest runner with HTML & JSON telemetry
│   └── execution_manager.py      # End-to-end orchestration pipeline
├── pages/
│   ├── base_page.py              # Explicit waits, resilient clicks, form helpers
│   ├── login_page.py             # SauceDemo login page object
│   ├── inventory_page.py         # Product catalog, sorting, image readiness & cart controls
│   ├── cart_page.py              # Shopping cart line items & navigation
│   └── checkout_page.py          # 3-step checkout workflow & totals parsing
├── tests/
│   ├── test_smoke_engine.py      # Engine launch & URL allowlist verification
│   ├── test_login.py             # Authentication positive, negative & boundary tests
│   ├── test_inventory.py         # Catalog visibility, sorting, add/remove & detail tests
│   ├── test_cart.py              # Cart counts, item fidelity, empty state & navigation
│   ├── test_checkout.py          # Checkout validation, calculations & order completion
│   └── test_ui_validation.py     # Element visibility, titles, nav links & image health
├── bug_engine/
│   ├── models.py                 # BugRecord & FailureContext models
│   ├── classifier.py             # Rule-based defect vs. infra/flaky triage classifier
│   ├── severity.py               # Severity & Priority assignment
│   ├── detector.py               # Bug ID generation & defect record builder
│   └── bug_reporter.py           # JSON and CSV bug report exporter
├── ai_analysis/
│   ├── analyzer.py               # Failure clustering, root-cause hypotheses & debug steps
│   └── llm_provider.py           # Optional OpenAI-compatible / Ollama enrichment
├── analytics/
│   ├── storage.py                # SQLite persistence layer
│   ├── metrics.py                # KPI & module-wise aggregations
│   ├── trends.py                 # Run-to-run regression diff & pass-rate trends
│   └── report_generator.py       # Consolidated JSON & CSV execution exports
├── framework_tests/
│   └── test_engine_units.py      # Unit tests for classifier, storage, regression & AI modules
├── utils/
│   ├── config.py                 # Environment-driven configuration dataclasses
│   ├── logger.py                 # Rotating file & console logging
│   ├── screenshot.py             # Unique failure screenshot capture
│   └── url_validator.py          # Authorized target domain enforcement
├── conftest.py                   # Pytest fixtures, CLI flags, screenshot & telemetry hooks
├── pytest.ini                    # Pytest markers and discovery defaults
├── run_suite.py                  # Terminal / CI execution entry point
├── requirements.txt              # Python dependencies
└── .env.example                  # Sample environment configuration
```

---

## Technology Stack

- **Automation & Testing**: Python 3, Selenium WebDriver, Selenium Manager, Pytest, Page Object Model (POM)
- **Analytics & Persistence**: Pandas, SQLite3
- **Reporting**: `pytest-html` (self-contained HTML), JSON, CSV
- **Dashboard & Visualization**: Streamlit, Plotly, Custom CSS
- **Cross-Platform**: Windows PowerShell & Linux/Bash compatible (`pathlib.Path` + `sys.executable`)

---

## Installation

### Windows (PowerShell)

```powershell
git clone <your-repo-url> TestPilot-AI
cd TestPilot-AI
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```

### Linux / macOS (Bash)

```bash
git clone <your-repo-url> TestPilot-AI
cd TestPilot-AI
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

---

## Execution Instructions

### 1. Launch Interactive QA Dashboard

```bash
streamlit run app/dashboard.py
```

### 2. Run Full Regression Suite via CLI (Generates HTML, JSON, CSV & SQLite History)

```bash
python run_suite.py
```

Run specific modules or test against SauceDemo's `problem_user` to inspect automated UI & functional defect detection:

```bash
python run_suite.py --modules tests/test_ui_validation.py tests/test_inventory.py --test-user problem_user
```

### 3. Run Pytest Directly

```bash
pytest -v
pytest tests/test_login.py --headless=false
pytest -m smoke
pytest framework_tests/ -v
```

---

## Sample Test Report Summary

Example execution output from `run_suite.py` (`reports/execution_<run_id>.json`):

```json
{
  "run_id": "RUN_20261208_112651_4C54",
  "target_url": "https://www.saucedemo.com/",
  "test_user": "problem_user",
  "total_tests": 13,
  "passed": 8,
  "failed": 5,
  "pass_rate": 61.54,
  "duration_sec": 61.08,
  "total_bugs": 5,
  "confirmed_bugs": 5
}
```

---

## Example Bug Report

Generated automatically in `reports/bugs_<run_id>.json` when `test_ui_all_product_images_loaded_and_unique` detected SauceDemo `problem_user` duplicate product images:

```json
{
  "bug_id": "BUG-001-184D42",
  "test_case_id": "tests/test_ui_validation.py::TestUIValidation::test_ui_all_product_images_loaded_and_unique",
  "title": "[UI Bug] Ui All Product Images Loaded And Unique",
  "category": "UI Bug",
  "severity": "Medium",
  "priority": "P2",
  "triage_status": "Confirmed App Defect",
  "is_confirmed_app_defect": true,
  "browser_info": "chrome 158.0.8127.108 (windows, headless=True)",
  "screenshot_path": "screenshots/tests_test_ui_validation_py_TestUIValidation_test_ui_all_pro_evidence_20261208_112715_358537.png",
  "execution_status": "FAILED"
}
```

---

## Optional AI / LLM Configuration

Core AI failure clustering and debugging guidance works **100% offline** via rule-based heuristics. To optionally enrich root-cause hypotheses with an OpenAI-compatible or local Ollama model, configure `.env`:

```env
TESTPILOT_LLM_PROVIDER=ollama
TESTPILOT_LLM_MODEL=llama3.1
TESTPILOT_LLM_BASE_URL=http://localhost:11434/v1
```

---

## Future Improvements

- Cross-browser execution matrix (Firefox and Edge via Selenium Manager).
- Parallel test execution (`pytest-xdist`) with worker-safe SQLite queuing.
- GitHub Actions CI workflow executing smoke & regression suites on pull requests.
- Visual pixel-diff baseline comparison for layout regression detection.
#   T e s t P i l o t - A I  
 