# Design doc: stage 1, Crease (the target app)

Status: **decisions made, ADRs 0001-0003 still to be written**

## Context

Third Umpire, the agent, needs a real system to investigate. Stage 1 delivers that system: Crease, a small order API for a cricket gear shop, deployed through a proper pipeline. It must be simple enough to understand fully and realistic enough to fail in interesting ways.

## Goals

- A public URL running the current `main` branch
- Every change goes through automated checks before production
- Any release can be rolled back in under 5 minutes
- We always know which commit is running (the agent needs this later)

## Non-goals

- A user interface, user accounts, or real payments
- High availability; free hosting sleeps when idle
- Full monitoring, which is stage 2. Stage 1 only writes structured logs

## Overview

```mermaid
flowchart LR
  Client -->|HTTPS| API[Order API<br/>FastAPI]
  API --> DB[(Postgres)]
  API -->|timeout + retry| Pay[Fake payment provider]
```

The payment provider starts as a stub inside the app, behind an interface. In stage 2 it becomes a separate service, so that we can make it slow or unavailable.

## API

| Endpoint | Purpose | Notes |
|---|---|---|
| `GET /products` | List products | Paginated |
| `POST /orders` | Place an order | Needs an API key and an `Idempotency-Key` header |
| `GET /orders/{id}` | Read an order | Needs an API key |
| `GET /health/live` | Is the process running? | Never touches the database |
| `GET /health/ready` | Can it serve traffic? | Checks the database |
| `GET /version` | Which commit is running? | Used by smoke tests, and later by the agent |

**Why the idempotency key?** If a client times out and retries, it must not create a second order. Same key and same body returns the original order. Same key with a different body is rejected.

## Data

- `products`: name, price, stock
- `orders`: order status (`pending`, `paid`, `failed`, `cancelled`), payment status (`unknown`, `charged`, `declined`, `refunded`), total, idempotency key (unique), created time
- `order_items`: order, product, quantity, price at purchase

Money is stored as whole paisa, never as floating point. Stock is reduced in the same transaction that creates the order, so two buyers can't get the last item. The payment call happens **outside** that transaction, because a slow provider would otherwise hold database locks. If payment is clearly declined, the order becomes `failed` and its stock is returned. A timeout is different: see below.

### When payment times out

1. The order stays `pending` with payment `unknown`. Its stock stays reserved.
2. A reconciliation job asks the provider what happened, using the same idempotency key.
3. If there is no answer after 15 minutes, the order becomes `cancelled` and its stock is released.
4. The job **keeps checking** the payment. If the customer was charged, it refunds them. The refund has its own idempotency key, so it can't be paid twice.

Order and payment have separate statuses because "cancelled, but we don't yet know if they paid" is a real state that one field can't express.

**How the job runs:** Railway's free plan has a small monthly allowance and at most three services, so we avoid running a separate worker all day. Proposal: a protected endpoint called by a scheduled GitHub Actions workflow. Scheduled runs can be late, so 15 minutes is a minimum, not an exact time.

## Path to production

```mermaid
flowchart LR
  PR[Pull request] --> Checks[Lint, types, tests,<br/>image build]
  Checks --> Main[Merge to main]
  Main --> Image[Publish image<br/>tagged with commit]
  Image --> Staging[Migrate + deploy staging]
  Staging --> Smoke[Smoke tests]
  Smoke --> Approve{You approve}
  Approve --> Prod[Migrate + deploy production]
  Prod --> Smoke2[Smoke tests]
```

- **Build once.** Production runs the exact image that was tested in staging.
- **Migrations stay backward compatible**, so the previous version still works after a rollback. Removing a column takes two releases.
- **Rollback** means redeploying the previous image. The database is not rolled back.

## Testing

| Level | What it covers | When it runs |
|---|---|---|
| Unit | Totals, state changes, validation | Every pull request |
| Integration | Real Postgres in a container: stock races, idempotency, migrations | Every pull request |
| Smoke | Health and version; one test order once ticket 7 is done | After every deployment |
| Load | Short run to record normal speed | Once, before the launch review |

## Cross-cutting concerns

- **Security:** API key on orders, input validation, rate limit, secrets only in the hosting and CI settings, dependency scanning. Product and order data is invented.
- **Observability:** JSON logs with request ID, route, status, duration, and commit. No secrets in logs.
- **Reliability:** timeouts on the database and payment calls. Retry payment only with the same idempotency key.
- **Cost:** $0. No paid service is needed in this stage.

**Service targets while awake:** 99% of requests succeed, and 95% finish within 300 ms, excluding the payment call. Cold starts are recorded separately and not hidden.

## Proposed technology

| Need | Proposal | Alternative | Why |
|---|---|---|---|
| API | FastAPI | Django | Small API; same language as the agent |
| Database | Neon Postgres | Render Postgres | Render's free database expires after 30 days |
| Hosting | Railway, from a Docker image | Render, own server | Free plan needs no payment card; Docker keeps a later move easy |
| CI/CD | GitHub Actions | GitLab CI | Free standard runners for public repositories |
| Structure | One app, clear modules | Microservices | One developer; nothing here needs independent scaling |

**Hosting changed during ticket 3 (2026-12-22).** The first plan was Render, but it asked for a payment card even with the free plan selected. Railway's free plan needs no card and runs our public image. The first deployment, set up by hand, reported the right commit at `/version`.

**Railway limits to plan around:** $5 of usage a month, after which services stop until the next month; one project with up to three services; idle services sleep. New accounts start on a trial of up to 30 days and must then switch to the free plan and redeploy.

**Check before relying on it:** that the pipeline can deploy a specific image tag to Railway. Ticket 4 needs this.

## Decisions for you

All four are settled. Decisions 2-4 each need a short ADR.

1. **Decided: the shop sells cricket gear.** It affects only names and sample data, so it needs no ADR.
2. **Decided: manual approval for production, automatic later.** Write this up as ADR 0002. We switch to automatic when all of these are true (starting proposal):
   - Smoke tests run after every deployment, and a failure rolls back automatically
   - An alert fires when errors or slowness rise after a release (needs stage 2)
   - The last 10 releases went out without the manual check catching anything the pipeline missed
3. **Decided: what happens when payment times out?** Stay `pending`, cancel after 15 minutes, keep checking, and refund if charged. Write this up as ADR 0001.
4. **Decided: one repository, separate folders.** Write this up as ADR 0003. The rules:
   - `shop/`, `agent/`, and `evals/` are separate; the agent never imports shop code and talks to it only over the network
   - Each app has its own image, secrets, and deployment
   - A change in one folder runs and deploys only what it affects
   - The agent's code-reading tool can see `shop/` only. `evals/` holds the correct answers, so commit messages must not reveal them either

## Delivery plan

Each ticket is one pull request. AI drafts the code. The owner makes the design decisions and approves the merge. Before a ticket is merged, the owner must:

1. **Explain** each file in their own words
2. **Break** it on purpose, predicting first what will fail
3. **Change** one small thing without AI, and make the tests pass

The last column shows how much of the ticket the owner should lead. **You**: lead every step, with AI explaining and drafting. **You + AI**: decide together, then review. **AI**: AI drafts it all, and the three checks above still apply.

| # | Ticket | Done when | Who |
|---|---|---|---|
| 1 | Repository, README, `/health/live`, first test | Test passes locally | You |
| 2 | CI: lint, types, tests, dependency scan | A broken test blocks a merge | You |
| 3 | Dockerfile, image publishing, first deployment | Public URL reports the right commit | You |
| 4 | Staging, production approval, smoke tests | A bad release stops at staging | You |
| 5 | Database, migrations, `/health/ready` | Migration runs in the pipeline | You + AI |
| 6 | Products endpoint and sample data | Paginated list, integration tested | AI |
| 7 | Orders with stock and idempotency | Two simultaneous buyers can't oversell | You + AI |
| 8 | Payment stub, timeout, retry | A timeout leaves the order `pending` with payment `unknown` | You + AI |
| 9 | Reconciliation job: expire, keep checking, refund | A late "charged" answer after cancellation causes exactly one refund | You + AI |
| 10 | Structured logs, API key, rate limit | One request can be traced by its ID | AI |
| 11 | Load test, rollback drill, database restore test, runbook, launch review | Rollback done in under 5 minutes, and timed | You |

Deployment comes at ticket 3, before any real feature. The riskiest unknown goes first, while the app is still small enough to debug easily.

## Finished when

All eleven tickets are merged, the launch checklist in [01-process.md](01-process.md) is complete, and you can explain the path from commit to production without notes. Then the app's features are frozen.
