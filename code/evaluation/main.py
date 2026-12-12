
#!/usr/bin/env python3
"""Independent structural and allocation-constraint evaluator."""
import csv
import json
import math
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "dataset"

HEADER = [
    "case_id",
    "allocations_json",
    "unallocated_budget_usd",
    "decision_metrics_json",
    "creative_recommendations_json",
    "comparisons_json",
    "evidence_refs_json",
    "rationale",
]

PROJECTION_STATUS = "projected_from_settled_history"
PROJECTION_METHOD = (
    "floor(booking quote / historical delivery spend * settled qualifying outcomes)"
)


def read(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def conn(name):
    c = sqlite3.connect(DATA / (name + ".sqlite"))
    c.row_factory = sqlite3.Row
    return c


def valid_primary(metric, request, allocation_amount):
    primary = metric.get("primary", {})
    status = primary.get("status")

    if status == "confirmed":
        return True

    if status != PROJECTION_STATUS:
        return False

    if request.get("objective") != "max_confirmed_outcomes":
        return False

    try:
        historical_spend = float(metric["spend_usd"])
        historical_outcomes = int(metric["historical_qualifying_outcomes"])
        booking_quote = float(metric["booking_quote_usd"])
        projected = int(metric["projected_outcomes"])
        primary_value = int(primary["value"])

        if historical_spend <= 0 or historical_outcomes <= 0:
            return False

        if booking_quote <= 0 or not math.isfinite(booking_quote):
            return False

        if abs(booking_quote - allocation_amount) > 0.011:
            return False

        if metric.get("projection_method") != PROJECTION_METHOD:
            return False

        expected = math.floor(
            booking_quote / historical_spend * historical_outcomes
        )

        return (
            projected == expected
            and primary_value == expected
            and primary.get("unit") == "count"
        )

    except (KeyError, TypeError, ValueError, OverflowError):
        return False


def main():
    reqs = read(DATA / "marketing_requests.csv")
    outs = read(ROOT / "output.csv")

    ads = conn("ads")
    scopes = conn("case_scopes")
    limits = conn("ad_limits")

    errors = []
    verdicts = []

    if len(outs) != len(reqs):
        errors.append(f"row count {len(outs)} != {len(reqs)}")

    if [x["case_id"] for x in outs] != [x["case_id"] for x in reqs]:
        errors.append("case_id order/coverage differs from input")

    byreq = {x["case_id"]: x for x in reqs}

    for r in outs:
        local = []
        req = byreq.get(r["case_id"])

        if not req:
            local.append("unknown case_id")
            verdicts.append((r["case_id"], local))
            continue

        parsed = {}

        for col in HEADER[1:7]:
            try:
                parsed[col] = json.loads(r[col])

                if (
                    col.endswith("_json")
                    and (
                        not isinstance(parsed[col], list)
                        or any(
                            not isinstance(v, dict)
                            for v in parsed[col]
                        )
                    )
                ):
                    local.append(f"{col} is not an array of objects")

            except Exception as e:
                local.append(f"invalid {col}: {e}")

        try:
            alloc = parsed.get("allocations_json", [])

            total = sum(float(a["allocation_usd"]) for a in alloc)
            budget = float(req["budget_usd"])

            if total > budget + 0.011:
                local.append("allocations exceed request budget")

            if abs(
                float(r["unallocated_budget_usd"]) - (budget - total)
            ) > 0.02:
                local.append("unallocated budget does not reconcile")

            metric = {
                (m.get("ad_variant_id"), m.get("scope", {}).get("scope_id")): m
                for m in parsed.get("decision_metrics_json", [])
            }

            byscope = {}
            byad = {}

            for a in alloc:
                aid = a["ad_variant_id"]
                sid = a["scope"]["scope_id"]
                amount = float(a["allocation_usd"])

                if amount <= 0 or not math.isfinite(amount):
                    local.append(f"{aid}/{sid} has invalid allocation amount")

                sr = scopes.execute(
                    "SELECT * FROM case_scopes WHERE scope_id=?",
                    (sid,),
                ).fetchone()

                ar = ads.execute(
                    "SELECT * FROM ads WHERE ad_id=?",
                    (aid,),
                ).fetchone()

                if (
                    not sr
                    or sr["case_id"] != r["case_id"]
                    or sr["eligible"] != 1
                ):
                    local.append(
                        f"{aid}/{sid} is not an eligible scope for this case"
                    )

                if (
                    not ar
                    or ar["campaign_id"] != req["campaign_id"]
                    or ar["ad_source"] != "campaign"
                ):
                    local.append(
                        f"{aid} is not a campaign ad for this request"
                    )

                mm = metric.get((aid, sid))

                if not mm:
                    local.append(f"{aid}/{sid} has no decision metric")
                else:
                    primary_ok = valid_primary(mm, req, amount)
                    secondary_ok = (
                        mm.get("secondary", {}).get("meets_limit") is True
                    )

                    if not primary_ok or not secondary_ok:
                        local.append(
                            f"{aid}/{sid} lacks valid primary evidence "
                            "or secondary-limit pass"
                        )

                byscope[sid] = byscope.get(sid, 0) + amount
                byad[(aid, sid)] = byad.get((aid, sid), 0) + amount

            for sid, amount in byscope.items():
                sr = scopes.execute(
                    "SELECT max_spend_usd FROM case_scopes WHERE scope_id=?",
                    (sid,),
                ).fetchone()

                if (
                    sr
                    and sr[0] is not None
                    and amount > float(sr[0]) + 0.011
                ):
                    local.append(f"{sid} allocation exceeds scope cap")

            for (aid, sid), amount in byad.items():
                lr = limits.execute(
                    """
                    SELECT max_spend_usd
                    FROM ad_limits
                    WHERE scope_id=?
                      AND ad_id=?
                      AND effective_on<=?
                      AND reported_on<=?
                    ORDER BY effective_on, reported_on
                    """,
                    (sid, aid, req["as_of"], req["as_of"]),
                ).fetchall()

                if lr:
                    cap = lr[-1][0]

                    if cap is not None and amount > float(cap) + 0.011:
                        local.append(
                            f"{aid}/{sid} allocation exceeds ad cap"
                        )

        except Exception as e:
            local.append(f"allocation validation exception: {e}")

        verdicts.append((r["case_id"], local))

        for e in local:
            errors.append(f"{r['case_id']}: {e}")

    report = ROOT / "code" / "evaluation" / "evaluation.md"

    with open(report, "w", encoding="utf-8", newline="\n") as f:
        f.write("# Evaluation report\n\n")
        f.write(
            "This is a deterministic structural and hard-constraint audit "
            "of the generated full-run output. It does not claim a human "
            "qualitative review of every creative recommendation. The "
            "worked 37-case sample was separately compared against the "
            "supplied reference output for allocations and primary/secondary "
            "metric values.\n\n"
        )
        f.write(
            f"- Scored requests: {len(reqs)}\n"
            f"- Output records: {len(outs)}\n"
            f"- Cases passing this audit: {sum(not e for _, e in verdicts)}\n"
            f"- Cases with hard-check findings: "
            f"{sum(bool(e) for _, e in verdicts)}\n\n"
        )
        f.write("## Per-case verdicts\n\n")

        for cid, es in verdicts:
            description = (
                "Output schema, budget reconciliation, case eligibility, "
                "campaign-ad membership, confirmed or validated "
                "settled-history projected primary evidence, "
                "secondary-limit pass, and applicable spend caps passed."
            )
            f.write(
                f"- **{cid}: {'PASS' if not es else 'FAIL'}** — "
                + ("; ".join(es) if es else description)
                + "\n"
            )

        if errors:
            f.write("\n## Findings\n\n")
            for e in errors:
                f.write(f"- {e}\n")

    if errors:
        print(
            f"FAIL: {len(errors)} hard-check findings; see {report}"
        )
        sys.exit(1)

    print(
        f"PASS: {len(verdicts)}/{len(reqs)} cases passed. Report: {report}"
    )


if __name__ == "__main__":
    main()
