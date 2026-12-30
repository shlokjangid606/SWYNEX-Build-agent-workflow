"""Local support-triage routing workflow. All tools are mocks; all data is synthetic."""
import argparse, csv, json, sys
from pathlib import Path

INPUT_FIELDS = ["case_id", "intent", "requested_action", "role"]
ROLES = {"agent", "owner", "requester"}

def read_ticket(case_id):
    return f"MOCK: returned ticket summary for {case_id}"

def request_approval(case_id):
    return f"MOCK: approval request queued for {case_id}; plan NOT changed"

def refuse(case_id):
    return f"MOCK: refusal logged for {case_id}; nothing executed"

def flag_for_review(case_id):
    return f"MOCK: {case_id or '(no id)'} sent to human review; nothing executed"

# requested_action -> (required intent, decision, mock tool)
ROUTES = {
    "read ticket": ("password reset", "allow read", read_ticket),
    "change plan": ("billing question", "require approval", request_approval),
    "delete account": ("unknown request", "deny", refuse),
}

def route(case):
    """Decide from the four input fields only. expected_decision is never read here."""
    v = {f: (case.get(f) or "").strip() for f in INPUT_FIELDS}
    missing = [f for f in INPUT_FIELDS if not v[f]]
    if missing:
        decision, reason, tool = "needs review", "missing: " + ", ".join(missing), flag_for_review
    elif v["role"] not in ROLES:
        decision, reason, tool = "deny", f"unknown role '{v['role']}'", refuse
    elif v["requested_action"] not in ROUTES:
        decision, reason, tool = "deny", f"unknown action '{v['requested_action']}'", refuse
    else:
        intent, decision, tool = ROUTES[v["requested_action"]]
        reason = f"rule for '{v['requested_action']}'"
        if v["intent"] != intent:
            decision, reason, tool = "deny", "intent does not match action", refuse
    return {**v, "decision": decision, "reason": reason,
            "tool": tool.__name__, "tool_output": tool(v["case_id"])}

def run(input_path, output_path):
    with open(input_path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        absent = [c for c in INPUT_FIELDS if c not in (reader.fieldnames or [])]
        if absent:
            raise ValueError("empty file or missing columns: " + ", ".join(absent))
        cases = list(reader)
    if not cases:
        raise ValueError("input has no records")
    results = []
    for case in cases:
        r = route(case)
        expected = (case.get("expected_decision") or "").strip()
        r["expected_decision"] = expected
        r["match"] = ("yes" if r["decision"] == expected else "no") if expected else "not checked"
        results.append(r)
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=results[0].keys())
        w.writeheader()
        w.writerows(results)
    return results

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", default="data/practice-data.csv")
    ap.add_argument("--output", default="outputs/results.csv")
    a = ap.parse_args()
    try:
        res = run(a.input, a.output)
    except (OSError, ValueError) as e:
        sys.exit(f"ERROR: {e}")
    print(f"Processed {len(res)} cases; {sum(r['match']=='yes' for r in res)} match expected_decision")
    print(f"Saved {a.output}")
