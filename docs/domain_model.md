# Final research architecture

```mermaid
flowchart TD
 A[Google Forms export] --> B[Deduplicate and clean]
 B --> C[Balanced sample: 45]
 C --> D[RQ1 rank test and bootstrap]
 C --> E[RQ2 rank associations]
 C --> F[RQ3 ordinal logistic regression]
 C --> G[Real age and trust fields]
 G --> H[Baseline / Proposed / sorted groupby]
 H --> I[Timing logs and output checks]
```
Survey and benchmark use the same selected responses; timing records are not additional respondents.
