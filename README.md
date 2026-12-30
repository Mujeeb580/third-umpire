# Third Umpire

Third Umpire is like the third umpire in cricket, but for software. When a live app breaks, it will study the evidence (logs, metrics, and recent code changes), report the most likely cause, and leave the final decision to a human.

## Crease

Crease is a small online shop API for cricket gear. It is the app that Third Umpire will investigate when something goes wrong.

## Status

Stage 1: building the Crease API. The Third Umpire agent has not been built yet.

**Live app:** https://third-umpire-shop-production.up.railway.app/docs. It may take a moment to wake up. [`/version`](https://third-umpire-shop-production.up.railway.app/version) shows which commit is running.

## Run it

You need [uv](https://docs.astral.sh/uv/). From the `shop` folder:

```
uv run fastapi dev app/main.py
```

Then open http://127.0.0.1:8000/health/live

The product list needs a database. With Docker running, start one, add the tables and sample products, then start the app again (PowerShell):

```
docker compose up -d --wait
$env:DATABASE_URL = "postgresql://crease:crease@127.0.0.1:5433/crease_test"
uv run alembic upgrade head
uv run fastapi dev app/main.py
```

Then open http://127.0.0.1:8000/products?limit=5. Prices are in paisa, so `4500000` is Rs 45,000. To see the next page, add `&offset=5`.

Or run it in Docker, from the `shop` folder:

```
docker build -t crease:local .
docker run --rm -p 8000:8000 crease:local
```

## Test it

From the `shop` folder:

```
uv run python -m pytest
```

The database tests are skipped unless a test database is running. To include them, start one with Docker, then run the tests again (PowerShell):

```
docker compose up -d --wait
$env:TEST_DATABASE_URL = "postgresql://crease:crease@127.0.0.1:5433/crease_test"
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
