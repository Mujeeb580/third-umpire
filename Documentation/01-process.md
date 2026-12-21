# From idea to production: where to start, where to end

This is the path our project follows. Companies name the steps differently and overlap them, but the questions stay much the same. Each phase ends at a **gate**: if you can't answer the gate question, you aren't ready to move on.

| # | Phase | Question it answers | What you produce | Gate |
|---|---|---|---|---|
| 1 | Problem | What hurts, for whom, and how will we know it's fixed? | Product brief | Can you state success as a number? |
| 2 | Design | What will we build, and why this way? | Design doc, decision records | Has someone challenged the trade-offs? |
| 3 | Plan | What is the smallest useful order of work? | Tickets with acceptance criteria | Can each ticket be merged on its own? |
| 4 | Build | Does each change work and stay readable? | Small pull requests with tests | Is CI green and the diff reviewed? |
| 5 | Evaluate | Is the AI good enough, safe enough, cheap enough? | Test dataset, scores, failure analysis | Does it beat the simple baseline? |
| 6 | Launch review | What happens when it breaks? | Checklist, runbook, rollback test | Have you actually practised a rollback? |
| 7 | Release | Can we expose it gradually? | Staging, then production | Do smoke tests pass after deployment? |
| 8 | Operate | Is it healthy right now? | Dashboards, alerts, postmortems | Does an alert reach you before a user complains? |
| 9 | Improve or retire | What did we learn? Is it still worth running? | New tickets, or a clean shutdown | Is the next change based on evidence? |

Phase 5 is the main addition for AI systems. Phases 4 and 5 run as a loop, and results from any phase can send you back to an earlier one.

## Where it starts and ends

- **Start:** a problem and a measurable result. Not a framework, a model, or a repository.
- **"Done" for one ticket:** merged, tested, deployed, visible in monitoring, and documented if behaviour changed.
- **End of a project:** a system is finished only when it's retired. Until then, someone operates it.

## What companies adjust

A two-person startup may do phases 1-3 in one page and an afternoon. A bank may add security, privacy, and compliance approvals. Scale the paperwork to the risk, but don't skip the questions.

## Decision records (ADRs)

Write one for each decision that would be expensive to reverse. Keep it under a page. Once accepted, don't rewrite it: a new record replaces it.

```markdown
# ADR 0001: <the decision, as a statement>
Status: proposed | accepted | superseded by ADR 000X
## Context
What forces this decision? Which 2-4 options did we consider?
## Decision
We will ...
## Consequences
What gets easier? What gets harder? What would make us change our mind?
```

## Launch review checklist

Condensed for a small service. Use it at the end of every stage that deploys something.

- [ ] Architecture diagram matches what is running
- [ ] Expected traffic is written down and a load test has been run
- [ ] Every external call has a timeout and a defined failure behaviour
- [ ] Database restore has been tested, not just configured
- [ ] Logs, metrics, and alerts work; one alert has been triggered on purpose
- [ ] Secrets are outside the repository; access is the minimum needed
- [ ] Release is repeatable, and rollback has been practised
- [ ] A runbook says what to do for the three most likely failures
- [ ] Spending limits are set for anything billed by usage

## Sources

- [Design Docs at Google](https://www.industrialempathy.com/posts/design-docs-at-google/): design doc structure and lifecycle (an engineer's write-up, not an official Google document)
- [GitLab AI feature development playbook](https://docs.gitlab.com/development/ai_features/ai_feature_development_playbook/): plan, develop, test and evaluate, launch and monitor, improve
- [Google SRE launch checklist](https://sre.google/sre-book/launch-checklist/): basis for the launch review (the original dates from about 2005)
- [AWS guidance on ADRs](https://docs.aws.amazon.com/prescriptive-guidance/latest/architectural-decision-records/adr-process.html): decision record process

The nine-phase table is our own synthesis of these, not one company's official process.
