# 🚀 TestPilot AI
### Intelligent UI Testing & Bug Detection Platform

**TestPilot AI** is a Python-based QA automation and intelligence platform that automates browser testing, detects UI defects, classifies failures, performs regression analysis, and generates actionable testing reports.

Built using Selenium WebDriver, Pytest, Python, SQLite, Streamlit, and Plotly.

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.x-blue?logo=python" />
  <img src="https://img.shields.io/badge/Selenium-Automation-green?logo=selenium" />
  <img src="https://img.shields.io/badge/Pytest-Testing-orange?logo=pytest" />
  <img src="https://img.shields.io/badge/Streamlit-Dashboard-red?logo=streamlit" />
  <img src="https://img.shields.io/badge/SQLite-Database-blue?logo=sqlite" />
  <img src="https://img.shields.io/badge/Status-Development-yellow" />
</p>

---

## 📌 Overview

Manual regression testing can slow down software releases, while conventional test runners often provide limited insight into why a test failed.

TestPilot AI addresses this problem by combining browser automation, structured defect classification, historical test tracking, and intelligent failure analysis into one centralized platform.

The system doesn't simply report whether a test passed or failed. It also captures evidence, categorizes failures, tracks regression patterns, and provides potential debugging explanations.

### 🎯 Problem Statement

QA teams need a reliable way to:

- Automate repetitive UI and functional testing.
- Identify and document application defects.
- Distinguish genuine application failures from automation and environment issues.
- Maintain historical test execution records.
- Detect regressions between successive test runs.
- Generate actionable reports for developers and QA engineers.

**Solution:** TestPilot AI provides an integrated testing framework with an interactive analytics dashboard.

---

## ✨ Key Features

| Feature | Description |
|---|---|
| Browser Automation | Automated browser interactions using Selenium WebDriver |
| Page Object Model | Maintainable and reusable test architecture |
| Automated Test Suite | 34 test cases covering major e-commerce workflows |
| Bug Detection | Automated defect identification and classification |
| Failure Evidence | Automatic screenshots and execution logs |
| Regression Analysis | Historical comparison of test executions |
| AI-Assisted Analysis | Failure clustering and potential root-cause suggestions |
| Analytics Dashboard | Interactive test performance visualization |
| Report Generation | HTML, JSON and CSV reports |
| Target Authorization | Configurable hostname allowlist for testing |

### 1. Selenium Automation Engine

- Chrome browser automation using Selenium Manager.
- Explicit waits and configurable timeouts.
- Reusable browser interaction methods.
- Headed and headless execution modes.
- Exception handling and browser lifecycle management.

### 2. Automated Functional Testing

The initial implementation uses [SauceDemo](https://www.saucedemo.com/) as the application under test.

**Testing modules:**

| Module | Test Coverage |
|---|---|
| Login | Authentication, invalid credentials and validation |
| Inventory | Product visibility, sorting and cart interactions |
| Cart | Item counts, product details and navigation |
| Checkout | Form validation and order completion |
| UI Validation | Element visibility, page titles and image health |

### 3. Bug Detection & Classification

TestPilot AI processes failed test executions and categorizes potential issues.

**Failure categories:**
- Functional Bugs
- UI Bugs
- Navigation Bugs
- Validation Bugs
- Timeout Errors
- Automation / Infrastructure Errors

**Severity classification:**

`Critical` · `High` · `Medium` · `Low`

**Priority classification:**

`P0` · `P1` · `P2` · `P3`

Each defect record can contain:

- Unique Bug ID
- Test Case ID
- Bug Description
- Category and Severity
- Priority
- Browser Information
- Timestamp
- Screenshot Evidence
- Triage Status

The classification engine distinguishes confirmed application defects from failures that still require investigation.

### 4. Screenshot & Evidence Engine

Whenever a test fails, the framework can:

- Capture browser screenshots.
- Generate unique evidence filenames.
- Associate screenshots with test cases and bug records.
- Store execution logs.
- Make evidence accessible through the dashboard.

### 5. Regression Testing

TestPilot AI maintains historical execution records using SQLite.

It identifies:

- Newly failing test cases.
- Previously failing tests that now pass.
- Changes in pass percentage.
- Module-wise execution performance.
- Historical testing trends.

### 6. AI-Assisted Failure Analysis

The platform includes an offline rule-based analysis engine with optional LLM integration.

Capabilities include:

- Failure pattern clustering.
- Exception message analysis.
- Potential root-cause identification.
- Suggested debugging steps.
- Similar failure grouping.

Optional integrations support OpenAI-compatible APIs and local Ollama models.

**Note:** AI-generated explanations are advisory and do not independently confirm application defects.

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    A["Streamlit QA Dashboard"] --> B["Execution Manager"]
    C["CLI Test Runner"] --> B

    B --> D["Test Discovery"]
    B --> E["Pytest Runner"]

    E --> F["Selenium Driver Factory"]
    E --> G["Page Object Model"]
    G --> H["Automated Test Suites"]

    H --> I["Screenshot & Logging Engine"]
    B --> J["Bug Detection & Classification"]

    J --> K["AI-Assisted Failure Analysis"]
    B --> L["Report Generator"]
    B --> M["SQLite Historical Storage"]

    M --> N["Analytics & Regression Engine"]
    N --> A
```

### 🔧 Project Structure

```text
TestPilot-AI/
│
├── app/
│   ├── dashboard.py
│   ├── components/
│   └── styles/
│       └── theme.css
│
├── automation/
│   ├── driver_factory.py
│   ├── test_discovery.py
│   ├── test_runner.py
│   └── execution_manager.py
│
├── pages/
│   ├── base_page.py
│   ├── login_page.py
│   ├── inventory_page.py
│   ├── cart_page.py
│   └── checkout_page.py
│
├── tests/
│   ├── test_smoke_engine.py
│   ├── test_login.py
│   ├── test_inventory.py
│   ├── test_cart.py
│   ├── test_checkout.py
│   └── test_ui_validation.py
│
├── bug_engine/
│   ├── models.py
│   ├── classifier.py
│   ├── severity.py
│   ├── detector.py
│   └── bug_reporter.py
│
├── ai_analysis/
│   ├── analyzer.py
│   └── llm_provider.py
│
├── analytics/
│   ├── storage.py
│   ├── metrics.py
│   ├── trends.py
│   └── report_generator.py
│
├── framework_tests/
│   └── test_engine_units.py
│
├── utils/
│   ├── config.py
│   ├── logger.py
│   ├── screenshot.py
│   └── url_validator.py
│
├── reports/
├── screenshots/
├── logs/
├── data/
│
├── conftest.py
├── pytest.ini
├── run_suite.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

---

## 🛠️ Technology Stack

| Technology | Application |
|---|---|
| Python | Core development |
| Selenium WebDriver | Browser automation |
| Pytest | Test execution and management |
| Page Object Model | Automation architecture |
| Pandas | Test result analysis |
| SQLite | Historical data storage |
| Streamlit | Interactive dashboard |
| Plotly | Data visualization |
| Pytest-HTML | HTML reporting |
| Git & GitHub | Version control |

---

## ⚙️ Installation & Setup

### Prerequisites

- Python 3.10 or newer
- Google Chrome
- Git
- Internet connection for initial dependency installation

### 1. Clone the Repository

```bash
git clone https://github.com/Ashmithhhh/TestPilot-AI.git

cd TestPilot-AI
```

### 2. Create a Virtual Environment

**Windows PowerShell**

```powershell
python -m venv .venv

.\.venv\Scripts\Activate.ps1
```

**Linux / macOS**

```bash
python3 -m venv .venv

source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Copy the example configuration:

**Windows:**

```powershell
Copy-Item .env.example .env
```

**Linux / macOS:**

```bash
cp .env.example .env
```

Configure the authorized testing domains and other settings as required by your installation.

---

## ▶️ Running TestPilot AI

### 1. Launch the Dashboard

```bash
streamlit run app/dashboard.py
```

The interactive dashboard provides access to test execution, analytics, bug intelligence, regression analysis and reports.

### 2. Execute the Complete Test Suite

```bash
python run_suite.py
```

This invokes the execution pipeline and stores results in the configured reporting and historical storage locations.

### 3. Execute Specific Testing Modules

```bash
python run_suite.py --modules tests/test_ui_validation.py tests/test_inventory.py
```

### 4. Run Tests Using Pytest Directly

```bash
pytest -v
```

Run a specific test module:

```bash
pytest tests/test_login.py -v
```

Run smoke tests:

```bash
pytest -m smoke
```

Run framework unit tests:

```bash
pytest framework_tests/ -v
```

---

## 📊 Dashboard & Analytics

The Streamlit dashboard contains six primary sections.

| Dashboard Module | Functionality |
|---|---|
| Overview | Test execution KPIs and overall performance |
| Execution Analytics | Pass/fail distribution and execution trends |
| Bug Intelligence | Defect classification and severity analysis |
| Regression Analysis | Historical test comparisons |
| Test Management | Test discovery and execution controls |
| Reports | HTML, JSON and CSV exports |

### Dashboard Screenshots

Add screenshots of the actual application here after capturing them.

Suggested screenshots:

1. Dashboard Overview
2. Execution Analytics
3. Bug Intelligence
4. Regression Analysis
5. Test Management
6. Generated Test Report

---

## 🐛 Example Bug Report

A generated bug record can contain information similar to the following:

```json
{
  "bug_id": "BUG-001-184D42",
  "category": "UI Bug",
  "severity": "Medium",
  "priority": "P2",
  "triage_status": "Confirmed App Defect",
  "execution_status": "FAILED",
  "screenshot_path": "screenshots/example.png"
}
```

This is an illustrative record structure; actual values are generated from test execution.

---

## 🧠 Optional AI Integration

Core failure classification and debugging guidance work using offline rule-based logic.

For optional local LLM integration, configure the following environment variables:

```env
TESTPILOT_LLM_PROVIDER=ollama
TESTPILOT_LLM_MODEL=llama3.1
TESTPILOT_LLM_BASE_URL=http://localhost:11434/v1
```

A compatible local Ollama model must be installed and running.

LLM integration is optional. The core testing and reporting functionality does not require a paid AI API.

---

## 🔐 Security & Testing Scope

TestPilot AI includes configurable target-domain restrictions through:

```env
TESTPILOT_ALLOWED_DOMAINS=www.saucedemo.com
```

Testing should only be performed against applications that the user owns or is explicitly authorized to test.

---

## 🚧 Future Improvements

- Cross-browser testing with Firefox and Edge.
- Parallel test execution using pytest-xdist.
- GitHub Actions CI/CD integration.
- Visual regression testing using screenshot comparison.
- Advanced failure clustering.
- Expanded test coverage and configurable test environments.
- Historical analytics improvements.

---

## 🎓 Learning Outcomes

This project demonstrates practical application of:

- Python programming and OOP.
- Selenium browser automation.
- Software testing fundamentals.
- Functional and regression testing.
- Page Object Model architecture.
- Bug tracking and defect classification.
- Linux commands and automation workflows.
- Data analysis and visualization.
- Database integration.
- Test reporting and debugging.

---

## 👨‍💻 Author

**Ashmith J**

B.Tech – Electronics and Communication Engineering

GitHub: [@Ashmithhhh](https://github.com/Ashmithhhh)

---

<p align="center">
  <b>TestPilot AI — Automate. Detect. Analyze. Improve.</b>
</p>

<p align="center">
  Built with Python, Selenium and a passion for software quality.
</p>