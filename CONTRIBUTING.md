# Contributing to PyFluentUI

## Development Setup

```bash
pip install -e ".[dev,imaging]"
pytest
```

## Guidelines
- Python 3.12+ with full type annotations on public APIs.
- Follow PEP 8 and PEP 257.
- Keep public control APIs completely decoupled from Tkinter internals.
- Every new control, layout panel, or core subsystem must include unit tests and documentation.
- Update `PROGRESS.md`, `FEATURE_STATUS.md`, and `DECISIONS.md` when completing milestones.
