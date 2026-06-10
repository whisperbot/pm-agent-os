# Doc Understanding Pack Schema

Use this schema when producing a Feishu document understanding artifact.

```yaml
document_meta:
  title: ""
  source_url: ""
  doc_type: "prd | planning | analysis | experiment | design | other"
  fetched_at: ""
  owners: []
  related_modules: []

executive_summary:
  one_liner: ""
  why_it_matters: ""
  current_status: ""

source_intent:
  primary_goal: ""
  intended_audience: []
  decision_needed: ""

key_facts:
  - fact: ""
    evidence_id: ""
    confidence: "high | medium | low"

rich_content_inventory:
  text_blocks: 0
  tables: []
  embedded_sheets: []
  images: []
  diagrams_or_whiteboards: []
  links: []
  comments: []

image_understanding:
  - evidence_id: ""
    asset_path_or_url: ""
    asset_type: "screenshot | diagram | whiteboard | chart | other"
    summary: ""
    extracted_entities: []
    workflow_or_relationships: []
    product_implications: []
    uncertainties: []

table_understanding:
  - evidence_id: ""
    table_name: ""
    columns: []
    semantic_summary: ""
    important_rows: []
    product_implications: []

sheet_understanding:
  - evidence_id: ""
    sheet_name: ""
    columns: []
    row_count: null
    semantic_summary: ""
    key_slices: []
    product_implications: []

links_and_dependencies:
  upstream_docs: []
  downstream_docs: []
  systems_or_tools: []
  xfn_owners: []

product_implications:
  value_claims: []
  scope_constraints: []
  metrics_and_measurement: []
  rollout_or_experiment: []
  compliance_or_region_constraints: []
  risks: []

open_questions:
  - question: ""
    owner: ""
    priority: "P0 | P1 | P2"
    why_it_blocks: ""

evidence_map:
  - evidence_id: ""
    source_type: "text | table | sheet | image | diagram | comment | link"
    location: ""
    supports: []

extraction_gaps:
  - gap: ""
    source_location: ""
    impact: ""
    suggested_fix: ""
```

Keep the pack short enough for runtime loading. Put raw exports, full table dumps, and media files in separate paths and reference them by `evidence_id`.
