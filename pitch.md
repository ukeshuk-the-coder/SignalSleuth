# SignalSleuth pitch | RouteMind AI

## Slide 1 | SignalSleuth
**It tests its own diagnosis.**  
Evidence-first incident diagnosis for data platforms.

## Slide 2 | Why
When a pipeline alert fires, engineers search across metrics, logs, tickets, and recent changes. SignalSleuth ranks likely causes and shows the records behind each one.

## Slide 3 | What is different
For every top candidate, SignalSleuth asks what evidence would disprove it, checks the available read-only evidence, and labels the candidate survived or rejected with citations. If the signal looks normal, it can return false alarm. If the evidence is thin, it says not enough evidence.

## Slide 4 | Demo and boundary
Run `python signalsleuth.py demo`. The scenarios include a real fault, a misleading recent deploy, a false alarm, and missing logs. The current demo uses local synthetic JSON and deterministic heuristics. There is no LLM step or live integration. It writes only a local report and leaves decisions to a human.
