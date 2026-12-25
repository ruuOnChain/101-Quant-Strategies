## What and why

## Checks

- [ ] `pytest -n auto` and `ruff check .` pass
- [ ] `python research/build_docs.py --check` passes
- [ ] No network calls, vendor SDKs, keys or raw market data

For a new strategy:

- [ ] The code is my own and the source of the idea is named
- [ ] Defaults come from the reasoning, not from tuning on the reported data

```
paste: quant101 lab <slug> --seeds 24
```
