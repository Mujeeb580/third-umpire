FROM python:3.14-slim

# Copy the uv program from its official image.
COPY --from=ghcr.io/astral-sh/uv:0.12.19 /uv /bin/uv

WORKDIR /code

# Install dependencies first. Docker reuses this step until they change.
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-cache

COPY app ./app
COPY alembic.ini ./
COPY migrations ./migrations

# Run as a normal user, not as root.
RUN useradd --create-home shop
USER shop

# Record which commit this image was built from.
ARG COMMIT_SHA=unknown
ENV COMMIT_SHA=$COMMIT_SHA

ENV PATH="/code/.venv/bin:$PATH"

# The hosting service can choose the port through PORT.
CMD ["sh", "-c", "exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
