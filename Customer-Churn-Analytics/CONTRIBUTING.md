# Contributing to TechM-Customer-Churn-Analytics

Thank you for your interest in contributing to this project! This document outlines the guidelines for contributing to the Customer Churn Analytics platform.

---

## 📋 Table of Contents

- [Code of Conduct](#code-of-conduct)
- [How to Contribute](#how-to-contribute)
- [Development Setup](#development-setup)
- [Branching Strategy](#branching-strategy)
- [Commit Message Guidelines](#commit-message-guidelines)
- [Pull Request Process](#pull-request-process)
- [Coding Standards](#coding-standards)
- [Documentation Standards](#documentation-standards)
- [Reporting Issues](#reporting-issues)

---

## Code of Conduct

This project adheres to a standard code of conduct. By participating, you are expected to:

- Use welcoming and inclusive language
- Respect differing viewpoints and experiences
- Accept constructive criticism gracefully
- Focus on what is best for the project and community

---

## How to Contribute

There are several ways to contribute:

1. **🐛 Bug Reports** — File a GitHub issue with detailed reproduction steps
2. **✨ Feature Requests** — Suggest new analytics features, KPIs, or ML improvements
3. **📖 Documentation** — Improve README, docs/, or inline code comments
4. **🔬 ML Improvements** — Add new models, tune hyperparameters, add SHAP explainability
5. **📊 Visualization** — Add new charts to the EDA pipeline
6. **🗄️ Database** — Optimize queries, add new tables, or improve the ETL loader

---

## Development Setup

### Prerequisites

- Python 3.9+
- MySQL 8.0+
- Git

### Local Setup

```bash
# 1. Fork the repository on GitHub
# 2. Clone your fork
git clone https://github.com/<your-username>/Telecom_Churn_Analysis.git
cd Telecom_Churn_Analysis/Customer-Churn-Analytics

# 3. Add the upstream remote
git remote add upstream https://github.com/AbhijaySinghPanwar/Telecom_Churn_Analysis.git

# 4. Create a virtual environment
python -m venv .venv
source .venv/bin/activate        # Linux/macOS
.venv\Scripts\activate           # Windows

# 5. Install dependencies
pip install -r requirements.txt

# 6. Configure MySQL in config/settings.py
```

---

## Branching Strategy

| Branch | Purpose |
|--------|---------|
| `main` | Production-ready code — protected |
| `develop` | Integration branch for features |
| `feature/<name>` | New features or improvements |
| `fix/<name>` | Bug fixes |
| `docs/<name>` | Documentation updates |
| `model/<name>` | ML model experiments |

```bash
# Create a feature branch
git checkout -b feature/add-xgboost-model

# Or a documentation branch
git checkout -b docs/improve-database-readme
```

---

## Commit Message Guidelines

Follow the **Conventional Commits** standard:

```
<type>(<scope>): <short description>

[optional body]

[optional footer]
```

### Types

| Type | When to Use |
|------|-------------|
| `feat` | New feature or capability |
| `fix` | Bug fix |
| `docs` | Documentation changes only |
| `refactor` | Code restructuring without feature/fix |
| `perf` | Performance improvements |
| `test` | Adding or updating tests |
| `chore` | Build process, dependency updates |
| `viz` | New visualization or chart |
| `model` | ML model changes |
| `db` | Database schema or query changes |

### Examples

```
feat(ml): add XGBoost classifier to model comparison
fix(kpi): correct revenue share percentage calculation
docs(readme): add SHAP explainability to future scope
model(rf): tune n_estimators and max_depth via GridSearchCV
db(mysql): add index on customerID for faster dashboard queries
```

---

## Pull Request Process

1. **Sync your fork** with upstream before creating a PR:
   ```bash
   git fetch upstream
   git rebase upstream/main
   ```

2. **Ensure your changes:**
   - Do not break any existing pipeline scripts
   - Follow the coding standards below
   - Include updated documentation for new features
   - Do not modify the raw data files in `data/raw/`
   - Do not modify trained model `.pkl` files unless retraining is intentional

3. **PR Template:** When opening a PR, include:
   - **What changed** and why
   - **How to test** the change
   - **Impact** on existing outputs (if any)

4. **Review Requirements:**
   - At least one approval from a maintainer
   - All checks must pass (if CI is configured)

---

## Coding Standards

### Python Style Guide

This project follows **PEP 8** with these additional conventions:

```python
# ✅ Good: Type hints on all function signatures
def load_csv(file_path: Union[str, Path]) -> Optional[pd.DataFrame]:
    ...

# ✅ Good: Full docstrings with Args and Returns
def evaluate_model(model: Any, X_test: pd.DataFrame, y_test: pd.Series, model_name: str) -> Dict[str, Any]:
    """
    Evaluates a trained classifier on the test set.

    Args:
        model: A fitted sklearn classifier.
        X_test: Test feature matrix.
        y_test: True labels.
        model_name: Human-readable model name for logging.

    Returns:
        Dict containing evaluation metrics.
    """

# ✅ Good: Logging instead of print() for pipeline messages
logger.info(f"Dataset loaded. Shape: {df.shape}")

# ❌ Bad: Bare print statements in pipeline scripts
print("Dataset loaded")
```

### File-Level Requirements

Each `src/*.py` script must:
- Have a module-level docstring with: Module, Phase, Description, Author, Standard
- Use `pathlib.Path` for all file operations (never raw strings)
- Resolve `PROJECT_ROOT` via `Path(__file__).resolve().parent.parent`
- Write to a dedicated log file via the logging infrastructure
- Handle exceptions with descriptive error messages

### Constants

- Add new project-wide constants to `src/utils/constants.py`
- Add new path or config settings to `config/settings.py`
- Use UPPER_SNAKE_CASE for all constants

---

## Documentation Standards

### Code Documentation

- All public functions must have docstrings with `Args:` and `Returns:` sections
- Module-level docstrings must include phase and description
- Complex business logic must include inline comments explaining the rationale

### Markdown Files

- Use proper heading hierarchy (H1 → H2 → H3)
- Include Mermaid diagrams for architecture and flow documentation
- Add tables for comparative data
- Use GitHub-flavored Markdown

### Report Updates

If your change affects generated outputs:
- Do **not** manually edit auto-generated files in `reports/`
- Update the generating script instead and re-run it

---

## Reporting Issues

When filing a bug report, please include:

1. **Python version:** `python --version`
2. **OS:** Windows / macOS / Linux
3. **Script that failed:** e.g., `src/06_kpi_engine.py`
4. **Error message:** Full traceback from the terminal or log file
5. **Steps to reproduce:** Exact commands run
6. **Expected vs. actual behavior**

```
GitHub Issue Template:

**Script:** src/XX_script_name.py
**Error:** [paste traceback here]
**Python Version:** 3.x.x
**OS:** Windows 11 / Ubuntu 22.04 / macOS 14
**Steps to reproduce:**
1. Run: python src/XX_script_name.py
2. Error occurs at: [describe]
**Expected behavior:** [what should happen]
**Actual behavior:** [what actually happens]
```

---

## Questions?

For questions, suggestions, or discussions, please open a GitHub Discussion or reach out via the repository's Issues tab.

---

*Thank you for contributing to TechM-Customer-Churn-Analytics!* 🙏
