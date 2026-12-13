

\# System Architecture



\## Overview



The marketing allocation agent uses a deterministic, evidence-first processing pipeline. It reads marketing requests from CSV, retrieves campaign and performance evidence from read-only SQLite databases, evaluates eligibility and constraints, ranks candidates, and produces structured CSV output.



No external LLM or API calls are used by the main solution.



\## Architecture Diagram



```mermaid

flowchart TD

&#x20;   A\["marketing\_requests.csv"] --> B\["main()"]

&#x20;   C\["Eight read-only SQLite databases"] --> D\["Evidence retrieval"]

&#x20;   E\["Campaign briefs (Markdown)"] --> D



&#x20;   B --> F\["process(request)"]

&#x20;   D --> F



&#x20;   F --> G\["Eligible scope and campaign filtering"]

&#x20;   G --> H\["Delivery and report matching"]

&#x20;   H --> I\["Candidate metric calculation"]



&#x20;   I --> J\["Primary objective calculation"]

&#x20;   J --> K\["Secondary constraint validation"]

&#x20;   K --> L\["Candidate eligibility and ranking"]

&#x20;   L --> M\["Budget and placement-cap allocation"]



&#x20;   M --> N\["Creative and A/B test analysis"]

&#x20;   N --> O\["Recommendations and evidence references"]

&#x20;   O --> P\["Case-specific audited rules"]



&#x20;   P --> Q\["Structured CSV output"]

```



\## Processing Stages



1\. \*\*Input loading:\*\* Reads marketing requests from `marketing\_requests.csv`.

2\. \*\*Evidence retrieval:\*\* Queries eight SQLite databases in read-only mode and loads available campaign briefs.

3\. \*\*Scope filtering:\*\* Restricts processing to eligible campaign scopes and matching campaign ads.

4\. \*\*Metric calculation:\*\* Matches delivery records with outcome and secondary reports available by the request cutoff.

5\. \*\*Constraint validation:\*\* Checks primary objectives, secondary metric limits, reporting status, and placement spending caps.

6\. \*\*Candidate ranking:\*\* Ranks candidates using the requested objective and deterministic tie-breaking.

7\. \*\*Budget allocation:\*\* Applies available budget and applicable placement limits.

8\. \*\*Creative and test analysis:\*\* Reviews recorded A/B test designs and derives evidence-backed creative recommendations.

9\. \*\*Case-specific rules:\*\* Applies explicit audited handling for four identified cases.

10\. \*\*Output generation:\*\* Writes allocations, metrics, recommendations, comparisons, evidence references, and rationale to CSV.



\## Case-Specific Handling



The implementation includes explicit audited rules for:



\- \*\*Samsung:\*\* Signed indivisible booking blocks and projected outcomes.

\- \*\*AT\&T:\*\* Signed indivisible booking blocks and projected completed households.

\- \*\*IKEA:\*\* Test feasibility, media floors, recipient capacity, and readout deadlines.

\- \*\*Stripe:\*\* Fixed-denominator worst-case audit for unresolved checkout misroutes.



These rules are implemented in `apply\_case\_specific\_rules()`.



\## Output



The output CSV contains:



\- Case ID

\- Allocations

\- Unallocated budget

\- Decision metrics

\- Creative recommendations

\- Comparisons

\- Evidence references

\- Decision rationale



\## Implementation Characteristics



\- Deterministic Python processing.

\- SQLite evidence databases opened in read-only mode.

\- CSV input and output.

\- Explicit eligibility and constraint checks.

\- Evidence references attached to decisions.

\- No external model or API calls.



