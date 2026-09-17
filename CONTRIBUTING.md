# Contributing

Changes should be small, reproducible, and scoped to one layer of the sensing
pipeline. Start with the v2 path for new work.

```bash
python -m pip install -e ".[dev]"
python -m pytest v2/tests -q
```

When adding a parser, include valid, truncated, malformed, and boundary-frame
tests. When changing numerical processing, include a deterministic fixture and
describe the expected scientific effect in the pull request.

Do not commit captures containing personal information, credentials, tokens,
or unreviewed large binary datasets. Keep claims about accuracy tied to a
published experiment and its measurement conditions.

Commits should identify the change clearly. The repository author identity is
Euaziel (`euaziell@gmail.com`).
