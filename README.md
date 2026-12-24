# SignalSleuth Level 1 prototype

**Team: RouteMind AI**  
IITM FedEx SMART Center Hackathon · Level 1

SignalSleuth is a local, read-only incident diagnosis proof of concept for the IITM FedEx SMART Center Hackathon. It ranks evidence around an abnormal signal, challenges up to three candidate causes, and labels each candidate `survived` or `rejected` with citations. The overall verdict can be `false alarm` or `not enough evidence`.

## One-command demo

Requires Python 3.10+ and no external packages.

```bash
python signalsleuth.py demo
```

The command writes `demo_out/approval_package.json` and prints the sample verdict plus four scenario checks: real fault, misleading recent deploy, false alarm, and missing logs. It exits with status 1 if any scenario check fails.

## Browser preview

Open `index.html` in Chrome or another browser. It is a self-contained local interface with scenario selection, evidence citations, human-review status, and a four-scenario checker. The browser preview uses the same deterministic heuristic rules with bundled synthetic examples; it needs no server or external services.

## What works

- Reads local JSON evidence and never connects to or changes an external system.
- Ranks evidence using timestamp proximity and service match.
- For each top candidate, checks explicit `disproves` references and whether the record is timestamped after the signal.
- Prints citations for supporting and disconfirming records.
- Does not label evidence timestamped after the signal as supporting evidence.
- Produces false-alarm and insufficient-evidence verdicts.
- Keeps a human approval gate and exposes no write actions.

## Limits

There is no LLM-driven agent step yet. This version uses deterministic heuristics. The disproof checks only inspect the supplied local evidence bundle. Scores are relevance ranks, not calibrated probabilities. Correlation does not prove causation. The sample records are synthetic. No benchmark or performance claim is made.

## Safety and usage declaration

The demo reads local JSON files and writes only its report under `demo_out/`. It has no network, shell, cloud, repository, or infrastructure integration. It includes no API key, password, token, or personal data. Models: none. External services: none.
