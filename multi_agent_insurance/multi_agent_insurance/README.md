# Multi-Agent Insurance Platform

A simple, self-contained base project demonstrating a **multi-agent
architecture** for an insurance business: independent, specialized agents
communicate through a shared message bus to process policy applications and
claims end to end — no single monolithic "if/else" pipeline, no external
dependencies required.

## Why multi-agent?

Each stage of insurance work (intake, risk scoring, underwriting, fraud
detection, claims adjudication, customer communication) is handled by its
own agent that:
- has **one clear responsibility**
- doesn't know about the other agents directly — only about the *topics* it
  publishes to and subscribes from
- can be replaced, tested, or upgraded (e.g. swap a rules-based risk agent
  for a trained ML model) without touching any other agent

## Architecture

```
                          ┌────────────────────┐
                          │     Message Bus     │  (pub/sub, in-memory)
                          └─────────┬──────────┘
             ┌────────────┬─────────┼─────────┬───────────────┐
             │            │         │         │               │
     ┌───────▼──────┐ ┌───▼────┐ ┌──▼──────┐ ┌▼───────────┐ ┌─▼────────────┐
     │ IntakeAgent   │ │ Risk   │ │Underwrit│ │ Fraud       │ │ CustomerSvc  │
     │               │ │Assess. │ │ing Agent│ │ Detection   │ │ Agent        │
     └───────────────┘ └────────┘ └─────────┘ └─────────────┘ └──────────────┘
                                                     │
                                              ┌──────▼───────┐
                                              │ ClaimsAgent   │
                                              └──────┬────────┘
                                              ┌──────▼───────┐
                                              │ PayoutAgent   │
                                              └───────────────┘
```

**Policy application pipeline** (topics in order):
```
application.new -> application.intake_complete -> application.risk_assessed -> policy.issued
                \-> application.rejected            \-> application.referred
```

**Claims pipeline** (topics in order):
```
claim.submitted -> claim.fraud_cleared -> claim.approved -> claim.paid
                \-> claim.flagged        \-> claim.rejected
```

`CustomerServiceAgent` subscribes across both pipelines to generate
customer-facing notifications at every key decision point.

## Project structure

```
multi_agent_insurance/
├── core/
│   ├── message_bus.py       # pub/sub bus all agents communicate through
│   └── orchestrator.py      # wires every agent together, exposes submit_* entry points
├── agents/
│   ├── base_agent.py        # shared agent interface
│   ├── intake_agent.py      # validates new applications
│   ├── risk_assessment_agent.py   # rules-based risk scoring
│   ├── underwriting_agent.py      # approve / decline / refer + pricing
│   ├── fraud_detection_agent.py   # screens claims for fraud signals
│   ├── claims_agent.py            # ClaimsAgent (adjudication) + PayoutAgent (disbursement)
│   └── customer_service_agent.py  # customer notifications for both pipelines
├── models/
│   └── entities.py          # Customer, PolicyApplication, Policy, Claim dataclasses
├── main.py                  # runnable end-to-end demo
├── requirements.txt
└── README.md
```

## Setup & usage

No external dependencies needed:

```bash
python main.py
```

This runs a full demo:
1. **Three policy applications** — one clean approval, one referred to a
   human underwriter (high risk score), one declined at intake (missing
   required data) — showing all three outcomes of the application pipeline.
2. **Three claims** against the approved policy — one clean claim that gets
   paid, one suspicious claim that gets flagged for investigation, and one
   large claim whose payout is capped at the policy's coverage limit.
3. A **summary table** of every application and claim's final state.

## Extending this base project

- **Swap in real ML models**: replace the rules in `risk_assessment_agent.py`
  or `fraud_detection_agent.py` with a trained model (e.g. load a
  `joblib` pipeline like the one from the companion "Predictive Insurance
  Analytics" project).
- **Add new agents**: e.g. a `ComplianceAgent` that audits every decision, or
  a `RenewalAgent` that reviews policies coming up for renewal — just
  subscribe to the relevant topic(s) on the bus.
- **Persist state**: currently everything lives in memory for the demo;
  swap in a database (SQLite/Postgres) behind the orchestrator for real use.
- **Real LLM-powered agents**: turn any agent into an LLM-backed one (e.g.
  using the Anthropic API) for tasks like summarizing claim descriptions or
  drafting customer communications in natural language.
- **Async / distributed**: the current bus is synchronous and in-process;
  for a production system you could swap it for a real message queue
  (RabbitMQ, Kafka, Redis Streams) so agents can run as separate services.

## Notes

- All monetary logic (premium pricing, risk scoring, fraud scoring) is
  intentionally simple and rules-based so the *architecture* is easy to
  follow — the numbers themselves are illustrative, not actuarially
  accurate.
- Every decision an agent makes is appended to the underlying object's
  `.notes` log (`application.notes`, `claim.notes`), so you always have a
  full audit trail of why something was approved, declined, or flagged.
