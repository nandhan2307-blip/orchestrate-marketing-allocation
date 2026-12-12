# Orchestrate December 2026 - Evidence-First Allocation Engine

## Requirements

- Python 3.10 or later
- Python standard library only; no third-party packages
- The supplied dataset directory alongside the extracted submission

## Run

From the repository root, with the supplied dataset present:

py .\code\main.py

This reads dataset/marketing_requests.csv and writes output.csv.

To use a different request file or output path:

py .\code\main.py --input .\dataset\sample_marketing_requests.csv --output .\sample_output_generated.csv

Run the independent evaluator after generating output.csv:

py .\code\evaluation\main.py

## Implementation

The agent is a deterministic Python implementation using local SQLite and CSV evidence. It does not make external LLM or API calls.

The engine applies request cutoffs, checks campaign and scope eligibility, evaluates primary and secondary metrics, observes available spend limits, and reconciles allocations against budgets. It distinguishes settled evidence from pending evidence and uses the requested objective when ranking eligible options.

For ordinary requests, it chooses a leading ad per eligible scope. It also supports sequential ad-specific top-up requests while tracking shared scope caps and individual ad limits.

Comparison reporting uses recorded experiment arms and changed/held-fixed elements. It avoids declaring a creative winner when the evidence does not support that conclusion.

Specialized handling includes:
- IKEA test-feasibility arithmetic, budget separation, and scheduling checks.
- Samsung and AT&T signed-block allocation checks using supplied booking and historical delivery evidence.
- Stripe best-case and worst-case secondary-metric auditing before approving the proposed treatment.

These are explicit deterministic rules, not general natural-language reasoning.

## Validation

The included evaluation report records a successful run of 500/500 cases against the supplied structural and hard-constraint evaluator.

The sample validation report records matching allocations and compared primary/secondary metric results for 37 worked sample requests.

The evaluator checks output coverage and structure, budget reconciliation, eligibility, campaign membership, supported primary evidence, secondary-limit passes, and applicable spend caps.

The usage report records zero external model calls, zero API usage, and zero estimated API cost.

## Limitations

A passing structural and hard-constraint evaluation does not prove that every strategic recommendation is optimal or that every bespoke natural-language instruction has been fully interpreted.

The implementation is deterministic and limited to the rules explicitly encoded in the program. Creative recommendations and experiment interpretations should be reviewed against the underlying evidence. The specialized rules described above apply to identified cases and should not be interpreted as universal handling of every possible scenario.

## Included files

- code/main.py - runnable allocation engine
- code/evaluation/main.py - independent evaluator
- code/evaluation/evaluation.md - full evaluation report
- code/evaluation/sample_validation.md - worked sample validation
- code/evaluation/usage_report.md - usage report
- agent-trace/ - available Claude Code session trace; partial, not a complete development history
- requirements.txt - dependency declaration
