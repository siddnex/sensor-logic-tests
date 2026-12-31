import csv
import json
import math

VALID_STATUSES = ("open", "pending", "closed")


def check_reading(value_text, threshold_text, status_text):
    status = str(status_text or "").strip().lower()
    value_raw = "" if value_text is None else str(value_text).strip()
    threshold_raw = "" if threshold_text is None else str(threshold_text).strip()

    if status not in VALID_STATUSES:
        return "FAULT", f"bad status '{status or 'missing'}'"

    if value_raw == "" or threshold_raw == "":
        return "FAULT", "missing value or threshold"

    try:
        value = float(value_raw)
        threshold = float(threshold_raw)
    except ValueError:
        return "FAULT", f"non-numeric value '{value_raw}'"

    if not (math.isfinite(value) and math.isfinite(threshold)):
        return "FAULT", f"non-finite value '{value_raw}'"

    if value < 0:
        return "FAULT", f"out-of-range negative value {value}"

    if value > threshold:
        return "ALERT", f"{value} > {threshold}"

    return "NOMINAL", f"{value} <= {threshold}"


def load_csv_rows(filename):
    with open(filename, "r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def load_json_rows(filename):
    with open(filename, "r", encoding="utf-8") as f:
        return json.load(f)


def check_dataset(label, rows, log):
    counts = {"NOMINAL": 0, "ALERT": 0, "FAULT": 0}
    log.append(f"--- {label} ({len(rows)} rows) ---")

    for i, row in enumerate(rows, start=1):
        sample_id = str(row.get("sample_id") or f"ROW-{i}").strip()
        sensor = str(row.get("sensor") or "").strip()
        state, reason = check_reading(
            row.get("value"),
            row.get("threshold"),
            row.get("status"),
        )
        counts[state] += 1
        log.append(f"{sample_id} | {sensor} | {state} | {reason}")

    log.append(f"Counts: {counts}")
    log.append("")
    return counts


def run_validation_cases(log):
    cases = [
        ("T01", "Normal input", "42", "60", "open", "NOMINAL"),
        ("T02", "Missing or empty input", "", "56", "open", "FAULT"),
        ("T03", "Constraint violation (negative)", "-5", "60", "open", "FAULT"),
        ("T04", "Out-of-range high value", "92", "52", "open", "ALERT"),
        ("T05", "Exact boundary value", "60", "60", "closed", "NOMINAL"),
        ("T06", "Non-finite NaN sample", "NaN", "56", "pending", "FAULT"),
    ]

    log.append("--- Validation Cases ---")
    rows_out = []
    passed = 0

    for test_id, case_name, val, thresh, status, expected in cases:
        observed, reason = check_reading(val, thresh, status)
        verdict = "PASS" if observed == expected else "FAIL"
        if verdict == "PASS":
            passed += 1
        evidence = f"val={val!r}, thresh={thresh}, status={status} -> {reason}"
        log.append(f"{test_id} | {verdict} | {case_name} | expected={expected} | observed={observed} | {evidence}")
        rows_out.append({
            "test_id": test_id,
            "test_case": case_name,
            "expected": expected,
            "observed": observed,
            "pass_fail": verdict,
            "evidence": evidence,
        })

    with open("validation_results.csv", "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["test_id", "test_case", "expected", "observed", "pass_fail", "evidence"],
        )
        writer.writeheader()
        writer.writerows(rows_out)

    log.append(f"Passed: {passed}/{len(cases)}")


def main():
    log = ["SWYNEX Task 03 - Test Results", ""]

    csv_rows = load_csv_rows("practice-data.csv")
    json_rows = load_json_rows("mock-input.json")

    check_dataset("practice-data.csv", csv_rows, log)
    check_dataset("mock-input.json", json_rows, log)

    parity_ok = csv_rows == [
        {k: str(v) for k, v in row.items()} for row in json_rows
    ]
    log.append(f"CSV vs JSON parity: {'PASS' if parity_ok else 'FAIL'}")
    log.append("")

    run_validation_cases(log)

    report = "\n".join(log) + "\n"
    with open("test_results.txt", "w", encoding="utf-8") as f:
        f.write(report)

    print(report)


if __name__ == "__main__":
    main()