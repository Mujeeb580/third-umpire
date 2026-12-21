# Product brief: Third Umpire, an AI incident investigator

Status: **draft, waiting for your review**

## Problem

When a live service breaks, an engineer has to search logs, metrics, and recent changes to find the cause. That search is slow, stressful, and often happens at night. Users are affected the whole time.

## User

The on-call engineer at a small software team without a dedicated reliability team.

## What we will build

An agent that receives an alert, investigates with read-only tools, and returns:

1. The most likely root cause, or an honest "not enough evidence"
2. The evidence, linked to real log lines, metrics, or commits
3. A proposed fix, which runs only after a human approves it

## Why this is worth building when products already exist

Major cloud and monitoring vendors sell agents like this, and similar open-source projects exist. We are not claiming a new idea. The portfolio value is in the proof:

- **Real failures.** We break a deployed app and investigate live signals. One [comparable public project](https://github.com/Sadhik07/ai-sre-agent) scores itself by replaying 11 recorded incidents, and its published 100% is for a rule-based baseline, not the AI.
- **Honest measurement.** We compare the agent with a simple rule-based baseline, on scenarios it was not tuned on.
- **Published failures.** We show what it gets wrong and why.

A [2026 review of the field](https://digyai.com/insights/ai-sre-agents-incident-response/) reports that on the hardest benchmarks, agents name the complete root cause in roughly a quarter to a half of incidents. Our app is far simpler, so our scores can't be compared with those. If we ever score 100%, we should suspect our test first.

## Success measures

These targets are starting guesses. We revise them once, after the first baseline run, and record why.

| Measure | Target |
|---|---|
| Correct root cause, held-out scenarios | At least 70%, and better than the rule-based baseline |
| Diagnoses citing real evidence | 100% (checked by code, not by the model) |
| Changes made without approval | 0 |
| Time from alert to report | Under 2 minutes |
| AI cost per investigation | Under $0.05 |

**Test set:** 30 scenarios: 20 for development and 10 held out until the end. With 10, each one moves the score by 10 points, so we always report the count (for example "7 of 10") alongside the percentage.

## Not doing

- Fixing incidents without a human
- Supporting other companies' systems
- Kubernetes, multi-agent setups, or training our own model
- Real customer data or real payments

## Biggest risks

| Risk | Response |
|---|---|
| Scenarios are too easy, so scores mean nothing | Add misleading clues, and include cases where the right answer is "not enough evidence" |
| Malicious text in logs steers the agent | Treat logs as untrusted, keep tools read-only, test with injection attacks |
| Free-tier limits block evals | Budget $5 of paid AI credit at stage 4 |
| The target app grows and eats the schedule | Freeze its features after stage 1 |

## Stages

1. Target app, live with CI/CD
2. Monitoring, alerts, and failure scripts
3. Investigation agent
4. Evals and baseline
5. Approval flow and security tests
6. Dashboard, demo video, write-up
