# Third Umpire

Third Umpire is like the third umpire in cricket, but for software. When a live app breaks, it will study the evidence (logs, metrics, and recent code changes), report the most likely cause, and leave the final decision to a human.

## Crease

Crease is a small online shop API for cricket gear. It is the app that Third Umpire will investigate when something goes wrong.

## Status

Stage 1: building the Crease API. The Third Umpire agent has not been built yet.

## Run it

You need [uv](https://docs.astral.sh/uv/). From the `shop` folder:

```
uv run fastapi dev app/main.py
```

Then open http://127.0.0.1:8000/health/live

## Test it

From the `shop` folder:

```
uv run python -m pytest
```

## Automatic checks

GitHub runs these on every pull request. To run them yourself, from the `shop` folder:

```
uv run ruff check .
uv run ruff format --check .
uv run mypy
uv run python -m pytest
uv audit
```

## Design

The plan and design decisions are in [Documentation](Documentation/).
