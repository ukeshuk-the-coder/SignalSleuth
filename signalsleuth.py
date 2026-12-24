import argparse
import json
import math
from datetime import datetime, timezone
from pathlib import Path


def dt(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(timezone.utc)


def investigate(signal, evidence):
    required = ("service", "metric", "observed", "threshold", "timestamp")
    missing = [key for key in required if key not in signal]
    if missing:
        raise ValueError("signal missing fields: " + ", ".join(missing))
    signal_time = dt(signal["timestamp"])
    abnormal = signal["observed"] > signal["threshold"]
    fired = bool(signal.get("alert_fired", abnormal))
    ranked = []
    by_id = {str(item.get("id")): item for item in evidence}
    for item in evidence:
        try:
            age = (signal_time - dt(item["timestamp"])).total_seconds() / 60.0
        except (KeyError, ValueError):
            continue
        same_service = item.get("service", "").casefold() == signal["service"].casefold()
        time_score = math.exp(-abs(age) / 30.0)
        score = 0.65 * time_score + 0.35 * float(same_service)
        ranked.append({"id": str(item.get("id", "unknown")), "source": item.get("source", "unknown"),
                       "kind": item.get("kind", "unknown"), "service": item.get("service", "unknown"),
                       "text": item.get("text", ""), "timestamp": item.get("timestamp", "unknown"),
                       "minutes_before_signal": round(age, 1), "score": round(score, 3)})
    ranked.sort(key=lambda item: item["score"], reverse=True)
    candidates = []
    for record in ranked[:3]:
        disconfirmers = []
        for other in evidence:
            if record["id"] in [str(x) for x in other.get("disproves", [])]:
                disconfirmers.append({"id": str(other.get("id", "unknown")), "source": other.get("source", "unknown"),
                                      "reason": other.get("text", "Explicitly contradicts this candidate.")})
        original = by_id.get(record["id"], {})
        if record["minutes_before_signal"] < 0:
            disconfirmers.append({"id": record["id"], "source": record["source"],
                                  "reason": "This record is timestamped after the signal onset, so it cannot explain the onset under the supplied timestamps."})
        candidates.append({"candidate_id": record["id"], "candidate": record["text"],
                           "supporting_citations": [] if disconfirmers else [{"id": record["id"], "source": record["source"]}],
                           "would_disprove": ["A verified record showing the change was absent or rolled back before onset.",
                                              "A verified dependency trace showing this event cannot affect the alerting service."],
                           "checked_read_only_evidence": disconfirmers,
                           "verdict": "rejected" if disconfirmers else "survived",
                           "rank_score": record["score"]})
    if fired and not abnormal:
        verdict = "false alarm"
    elif not abnormal:
        verdict = "no threshold breach"
    elif not candidates:
        verdict = "not enough evidence"
    elif not any(candidate["verdict"] == "survived" for candidate in candidates):
        verdict = "not enough evidence"
    else:
        verdict = "incident likely; human verification required"
    confidence = "low" if len(candidates) < 2 else ("medium" if len(candidates) < 4 else "high")
    return {"incident_id": signal.get("incident_id", "unspecified"), "service": signal["service"],
            "observed": signal["observed"], "threshold": signal["threshold"], "verdict": verdict,
            "confidence": confidence, "candidates": candidates,
            "evidence_count": len(evidence), "read_only": True,
            "approval_gate": "awaiting human review", "write_actions_available": False,
            "limitations": ["Correlation does not prove causation.", "Rank scores are heuristic relevance, not calibrated probabilities.",
                            "Disproof checks use only records in the supplied local evidence bundle."]}


def scenario(name, signal, evidence, predicate):
    result = investigate(signal, evidence)
    passed = bool(predicate(result))
    print(f"{'PASS' if passed else 'FAIL'} | {name} | verdict={result['verdict']} | candidates={len(result['candidates'])}")
    return passed


def run_demo():
    root = Path(__file__).parent
    signal = json.loads((root / "sample" / "signal.json").read_text(encoding="utf-8-sig"))
    evidence = json.loads((root / "sample" / "evidence.json").read_text(encoding="utf-8-sig"))
    result = investigate(signal, evidence)
    out = root / "demo_out"
    out.mkdir(exist_ok=True)
    (out / "approval_package.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print("SignalSleuth sample demo")
    print(f"verdict={result['verdict']} | confidence={result['confidence']} | read_only={result['read_only']}")
    for item in result["candidates"]:
        refs = ",".join(x["id"] for x in item["supporting_citations"] + item["checked_read_only_evidence"])
        print(f"candidate {item['candidate_id']}: {item['verdict']} | citations={refs}")
    print("Four scenario checks")
    real = {"service":"pipe","metric":"latency","observed":40,"threshold":20,"timestamp":"2026-12-24T16:00:00Z","alert_fired":True}
    misleading = [
      {"id":"D","timestamp":"2026-12-24T15:59:00Z","service":"pipe","kind":"deploy","source":"changes","text":"recent deploy candidate"},
      {"id":"C","timestamp":"2026-12-24T16:00:00Z","service":"pipe","kind":"verification","source":"audit","text":"verified deploy was not applied","disproves":["D"]},
      {"id":"M","timestamp":"2026-12-24T15:58:00Z","service":"pipe","kind":"metric","source":"metrics","text":"retry count increased"}]
    clean = {"service":"pipe","metric":"latency","observed":8,"threshold":20,"timestamp":"2026-12-24T16:00:00Z","alert_fired":True}
    missing = {"service":"pipe","metric":"latency","observed":40,"threshold":20,"timestamp":"2026-12-24T16:00:00Z","alert_fired":True}
    checks = [
      scenario("real fault", real, [{"id":"R","timestamp":"2026-12-24T15:59:00Z","service":"pipe","kind":"metric","source":"metrics","text":"retry spike"},{"id":"L","timestamp":"2026-12-24T15:58:00Z","service":"pipe","kind":"log","source":"logs","text":"backlog rising"}], lambda r: r["verdict"].startswith("incident likely") and any(c["verdict"]=="survived" for c in r["candidates"])),
      scenario("misleading recent deploy", real, misleading, lambda r: any(c["candidate_id"]=="D" and c["verdict"]=="rejected" and c["checked_read_only_evidence"] for c in r["candidates"])),
      scenario("false alarm", clean, [], lambda r: r["verdict"]=="false alarm"),
      scenario("missing logs", missing, [], lambda r: r["verdict"]=="not enough evidence")]
    print(f"Scenario summary: {sum(checks)}/{len(checks)} passed")
    return all(checks)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="SignalSleuth read-only incident diagnosis demo")
    parser.add_argument("command", nargs="?", choices=["demo"], default="demo")
    args = parser.parse_args()
    raise SystemExit(0 if run_demo() else 1)
