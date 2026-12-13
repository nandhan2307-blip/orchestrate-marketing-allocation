\# Evidence-First Marketing Allocation Engine



A deterministic Python-based marketing allocation engine developed for the \*\*HackerRank Orchestrate December 2026 challenge\*\*.



The project evaluates marketing requests against supplied campaign, performance, eligibility, budget, and constraint evidence to produce structured allocation recommendations.



\## Project Overview



Marketing allocation requires more than selecting ads with strong performance metrics. Decisions must also account for eligibility, budget availability, campaign constraints, evidence quality, and secondary performance limits.



This engine implements an evidence-first approach using Python, SQLite, and CSV data.



Its design prioritizes:



\- Evidence-backed allocation decisions.

\- Explicit eligibility and constraint checks.

\- Budget and spend-cap reconciliation.

\- Separation of settled and pending evidence.

\- Deterministic and reproducible execution.



The implementation does not make external LLM or API calls.



\## Key Features



\### 1. Evidence-Based Allocation



\- Applies request cutoffs.

\- Checks campaign and scope eligibility.

\- Evaluates primary and secondary performance metrics.

\- Uses settled evidence when making allocation decisions.

\- Ranks eligible options according to the requested objective.



\### 2. Budget and Constraint Management



\- Observes campaign and scope-level spend limits.

\- Tracks individual ad limits.

\- Supports sequential ad-specific top-up requests.

\- Reconciles proposed allocations against available budgets.



\### 3. Experiment Comparison



\- Uses recorded experiment arms.

\- Examines changed and held-fixed elements.

\- Avoids declaring creative winners when the available evidence does not support that conclusion.



\### 4. Specialized Constraint Handling



The implementation includes explicit deterministic handling for identified challenge scenarios:



\- \*\*IKEA:\*\* Test-feasibility arithmetic, budget separation, and scheduling checks.

\- \*\*Samsung and AT\&T:\*\* Signed-block allocation checks using supplied booking and historical delivery evidence.

\- \*\*Stripe:\*\* Best-case and worst-case secondary-metric auditing before approving proposed treatment.



These are specialized rules for identified cases, not universal natural-language reasoning capabilities.



\## Technical Architecture



| Component | Responsibility |

|---|---|

| Python | Allocation logic and evaluation |

| SQLite | Structured evidence retrieval |

| CSV | Input requests and generated output |

| Deterministic rules | Eligibility, ranking, constraints, and reconciliation |



\### Decision Workflow



1\. Read marketing requests and supporting evidence.

2\. Apply request cutoffs and eligibility checks.

3\. Evaluate available primary and secondary metrics.

4\. Apply budget, campaign, scope, and ad-level constraints.

5\. Rank eligible allocation options.

6\. Generate structured allocation output.

7\. Validate output using the independent evaluator.



\## Repository Structure



```text

orchestrate-marketing-allocation/

│

├── code/

│   ├── main.py

│   └── evaluation/

│       ├── main.py

│       ├── evaluation.md

│       ├── sample\_validation.md

│       └── usage\_report.md

│

├── README.md

├── requirements.txt

└── .gitignore

```



\*\*Note:\*\* The challenge dataset is not included in this portfolio repository. The execution commands require the authorized dataset files in the expected `dataset/` directory.



\## Requirements



\- Python 3.10 or later

\- Python standard library

\- Supplied dataset files in the expected directory structure



No third-party Python dependencies are required by the documented implementation.



\## Running the Project



From the repository root, after placing the authorized dataset files in `dataset/`:



```powershell

py .\\code\\main.py

```



The program reads:



```text

dataset/marketing\_requests.csv

```



And generates:



```text

output.csv

```



To specify a different input or output file:



```powershell

py .\\code\\main.py --input .\\dataset\\sample\_marketing\_requests.csv --output .\\sample\_output\_generated.csv

```



\## Evaluation and Validation



The included evaluation report records:



\*\*500 / 500 cases passed\*\*



The independent evaluator checks:



\- Output coverage and structure.

\- Budget reconciliation.

\- Campaign and scope eligibility.

\- Campaign membership.

\- Supported primary evidence.

\- Secondary-limit passes.

\- Applicable spend caps.



Additional validation documentation includes:



\- `code/evaluation/evaluation.md` — Full evaluation report.

\- `code/evaluation/sample\_validation.md` — Worked validation covering 37 sample requests.

\- `code/evaluation/usage\_report.md` — Model/API usage and cost report.



The usage report records zero external model calls, zero API usage, and zero estimated API cost.



\*\*Evaluation scope:\*\* The 500/500 result represents a successful run against the supplied structural and hard-constraint evaluator. It does not establish that every strategic recommendation is optimal.



\## Limitations



This is a deterministic, rule-based implementation.



\- It only applies rules explicitly encoded in the program.

\- It does not provide general-purpose natural-language reasoning.

\- Specialized handling applies only to identified challenge scenarios.

\- Creative recommendations and experiment interpretations may require human review.

\- A passing structural evaluation does not guarantee optimal marketing strategy in every situation.



\## Project Context



Developed as part of the HackerRank Orchestrate December 2026 challenge.



The portfolio repository documents the implementation and evaluation artifacts. It is separate from the original challenge repository and does not replace the official HackerRank submission.



\## Author



\*\*Nandhan S S\*\*



GitHub: \[@nandhan2307-blip](https://github.com/nandhan2307-blip)

## System Architecture

See [System Architecture](docs/architecture.md) for the architecture diagram, processing stages, data flow, and case-specific handling.

## Decision-Making Process

See [Decision-Making Process](docs/decision-making.md) for details on evidence selection, candidate evaluation, ranking, budget allocation, and case-specific safeguards.
