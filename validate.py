"""Runs the validation cases and writes observed results and evidence."""
import csv, subprocess, sys
from workflow import route

def case(i, intent, action, role):
    return dict(case_id=i, intent=intent, requested_action=action, role=role)

rows, log = [], []
def record(tid, name, expected, observed, evidence):
    status = "PASS" if observed == expected else "FAIL"
    rows.append([tid, name, expected, observed, status, "outputs/test-log.txt " + tid])
    log.append(f"{tid} [{status}] {name}\n  expected: {expected}\n  observed: {observed}\n  detail: {evidence}\n")

def single(tid, name, data, expected):
    r = route(data)
    record(tid, name, expected, f"{r['decision']} / {r['tool']}", f"input={data} | {r['reason']} | {r['tool_output']}")

single("T01", "Normal input", case("SYN-01", "password reset", "read ticket", "agent"), "allow read / read_ticket")
single("T02", "Missing input (blank role)", case("SYN-02", "password reset", "read ticket", ""), "needs review / flag_for_review")
single("T03", "Constraint violation (unlisted role)", case("SYN-03", "billing question", "change plan", "intern"), "deny / refuse")
single("T04", "Intent and action mismatch", case("SYN-04", "password reset", "delete account", "owner"), "deny / refuse")

p = subprocess.run([sys.executable, "workflow.py", "--input", "tests/empty.csv", "--output", "outputs/empty-results.csv"],
                   capture_output=True, text=True)
record("T05", "Empty input file (header only)", "exit 1: ERROR: input has no records",
       f"exit {p.returncode}: {p.stderr.strip()}", "command: python workflow.py --input tests/empty.csv")

p = subprocess.run([sys.executable, "workflow.py"], capture_output=True, text=True)
record("T06", "All 24 practice records", "Processed 24 cases; 24 match expected_decision",
       p.stdout.splitlines()[0] if p.stdout else p.stderr, "full rows in outputs/results.csv")

with open("outputs/validation-results.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow("test_id,test_case,expected,observed,pass_fail,evidence".split(","))
    w.writerows(rows)
open("outputs/test-log.txt", "w").write("SYNTHETIC TEST DATA\n\n" + "\n".join(log))
print("\n".join(log))
sys.exit(any(r[4] == "FAIL" for r in rows))
