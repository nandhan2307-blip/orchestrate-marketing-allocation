# Worked-sample validation

The solution was executed against all 37 rows in `dataset/sample_marketing_requests.csv` using the supplied SQLite evidence.

- Allocation tuples `(ad_variant_id, scope_id, allocation_usd)`: exact match for all 37 cases.
- Primary and secondary metric names, values, statuses, and secondary `meets_limit` values: exact match for every expected ad/scope metric present in the worked output.
- Allocation matching is compared as sets, so equivalent ordering is accepted.

This validates the sample's numerical allocation/metric reconstruction. It does not establish semantic correctness for all natural-language instructions in the 500 scored requests.
