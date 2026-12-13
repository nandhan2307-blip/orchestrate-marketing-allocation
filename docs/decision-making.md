\# Decision-Making Process



\## Overview



The marketing allocation agent follows a deterministic, evidence-first approach. It evaluates available campaign evidence, applies eligibility and performance constraints, ranks eligible candidates, and allocates budget within the applicable limits.



The implementation does not use an external language model or API to make allocation decisions.



\## 1. Request and Evidence Selection



For each marketing request, the agent:



\- Reads the request and its decision cutoff.

\- Identifies the eligible campaign scopes.

\- Retrieves ads associated with the relevant campaigns.

\- Reads delivery, outcome, secondary metric, and experiment evidence from the SQLite databases.

\- Loads the available campaign brief.



Evidence is evaluated with respect to the request's cutoff so that later reports do not influence an earlier decision.



\## 2. Candidate Evaluation



Each candidate is evaluated using the evidence available for its campaign and placement.



The evaluation considers:



\- Whether the candidate belongs to an eligible scope.

\- Whether relevant delivery evidence exists.

\- Whether outcome and secondary reports are available by the cutoff.

\- Whether the reporting status permits the metric to be used.

\- Whether the candidate satisfies the requested primary objective.

\- Whether applicable secondary metric constraints are satisfied.



The implementation calculates primary and secondary metrics using dedicated metric-processing functions.



\## 3. Eligibility and Constraint Checks



Candidates that do not satisfy the applicable requirements are not treated as eligible allocation options.



The agent checks relevant constraints, including:



\- Primary objective requirements.

\- Secondary metric limits.

\- Reporting availability and status.

\- Placement-level spending caps.

\- Available budget.



These checks help prevent an attractive primary metric from overriding a hard constraint.



\## 4. Candidate Ranking



Eligible candidates are ranked according to the objective specified in the request.



The ranking process uses calculated evidence-based metrics and deterministic tie-breaking. It does not rely on random selection or an external model.



Ranking determines candidate priority; it does not independently authorize spending beyond the available budget or applicable caps.



\## 5. Budget Allocation



The allocation stage considers:



\- Total available budget.

\- Candidate ranking.

\- Applicable placement spending limits.

\- The amount that can be allocated while respecting the constraints.



The agent records any budget that remains unallocated rather than assuming that the full budget must always be spent.



\## 6. Creative and Experiment Analysis



The implementation also examines recorded creative and A/B test evidence.



It produces creative recommendations and comparisons based on the available evidence and records supporting evidence references in the output.



These recommendations should be interpreted within the limits of the recorded experiment data; they are not a guarantee of future performance.



\## 7. Audited Case-Specific Rules



The implementation includes explicit handling for four identified cases:



\### Samsung



Handles signed, indivisible booking blocks and projected outcomes.



\### AT\&T



Handles signed, indivisible booking blocks and projected completed households.



\### IKEA



Checks test feasibility, media floors, recipient capacity, and readout deadlines.



\### Stripe



Applies a fixed-denominator worst-case audit for unresolved checkout misroutes.



These rules are implemented in `apply\_case\_specific\_rules()`.



\## 8. Output and Traceability



The agent writes a structured CSV output containing:



\- Case ID.

\- Allocations.

\- Unallocated budget.

\- Decision metrics.

\- Creative recommendations.

\- Comparisons.

\- Evidence references.

\- Decision rationale.



The evidence references and rationale make the resulting decisions easier to inspect and audit.



\## 9. Limitations



The solution is deterministic and depends on the quality and completeness of the supplied evidence.



Its evaluation results demonstrate structural and hard-constraint validation, not proof of globally optimal marketing outcomes.



The implementation does not independently verify external campaign data, predict guaranteed future results, or use an external LLM to interpret arbitrary requests.



\## Summary



The decision process follows a consistent sequence:



1\. Read the request and cutoff.

2\. Retrieve relevant campaign evidence.

3\. Evaluate candidate metrics.

4\. Apply eligibility and constraint checks.

5\. Rank eligible candidates.

6\. Allocate within budget and placement limits.

7\. Analyze creative and experiment evidence.

8\. Apply audited case-specific rules.

9\. Produce structured, evidence-referenced output.

