# SignalSleuth: test the diagnosis before handing it over

**IITM FedEx SMART Center Hackathon, Level 1**  
**Team: RouteMind AI**

SignalSleuth starts with one abnormal platform signal and ranks nearby evidence by time and service. It then challenges up to three candidate causes against the evidence bundle. Each candidate shows the evidence that supports it, what would disprove it, what disconfirming evidence the system checked, and whether it survived or was rejected.

## Workflow

1. Read the alert and local evidence bundle.
2. Rank candidate causes by temporal proximity and service overlap.
3. Check for explicit disproof records and events timestamped after the signal.
4. Cite supporting and disconfirming records.
5. Return false alarm, not enough evidence, or an incident hypothesis for human verification.

## Safety and scope

The prototype uses deterministic heuristics, not an LLM. It reads local JSON and writes a report file only. It has no live data adapters or write tools. A surviving hypothesis is not proof of causation. All sample incidents are synthetic.

## Evaluation

The one-command demo prints real-fault, misleading-deploy, false-alarm, and missing-logs scenario results. A production pilot should measure citation validity, top-k root-cause recall, false-cause rate, and time to first useful evidence against a labeled incident set.
