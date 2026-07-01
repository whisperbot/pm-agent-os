# Doc Understanding Pack Schema v3.2

This schema covers the full structured output of `feishu2structured.py` — both the document-level metadata and the per-block structured representation.

```yaml
# =========================================================================
# TOP-LEVEL
# =========================================================================
schema_version: "3.2.0"
document_meta:
  source_url: ""
  doc_token: ""
  canonical_token: ""
  canonical_type: "doc | docx | sheet | file | slides | bitable"
  title: ""
  wiki_node: null
  fetched_at: ""
  lark_cli:
    version: ""
    supports_json_flag: true
    supports_format_json: true

runtime:
  multimodal:
    status: "ok | skipped"
    provider: "modelhub | openai | custom"
    model: ""
    endpoint_configured: true
    api_key_configured: true
    live_check: "ok | skipped | key_checked_only"

# =========================================================================
# DOCUMENT SUMMARY
# =========================================================================
summary:
  stats:
    total_blocks: 0
    headings: 0
    tables: 0
    images: 0
    whiteboards: 0
    callouts: 0
    grids: 0
    code_blocks: 0
    citations: 0
  outline:
    - level: 1-5
      text: ""

# =========================================================================
# COMMENTS (new in v3.1)
# =========================================================================
comments:
  status: "ok | partial | skipped | unavailable"
  file_token: ""
  file_type: "doc | docx | sheet | file | slides | bitable"
  counts:
    total: 0
    open: 0
    solved: 0
    images: 0
    images_understood: 0
    images_needing_retry: 0
  items:
    - comment_id: ""
      status: "open | solved"
      is_solved: false
      is_whole: false
      quote: ""          # quoted text or block label from the doc
      parent_token: ""
      parent_type: ""
      user_id: ""
      solver_user_id: ""
      create_time: null
      update_time: null
      reply_count: 0
      image_count: 0
      image_tokens: []
      replies:
        - reply_id: ""
          user_id: ""
          create_time: null
          update_time: null
          text: ""
          image_tokens: []
          images:
            - token: ""
              needs_multimodal: true
              needs_retry: false
              multimodal_understanding: ""
              multimodal_error: ""
          reactions: []
  extraction_gaps:
    - gap: ""
      source_location: ""
      impact: ""
      suggested_fix: ""

# Top-level extraction gaps may repeat comment gaps for runtime visibility.
extraction_gaps:
  - gap: ""
    source_location: ""
    source_type: "image | whiteboard | comment | comment_image | Feishu comments API | other"
    impact_level: "critical | useful | decorative | unknown"
    impact: ""
    suggested_fix: ""

retry_manifest:
  - source_type: "image | whiteboard | comment_image"
    source_location: ""
    comment_id: ""
    reply_id: ""
    reason: ""
    impact_level: "critical | useful | decorative | unknown"
    suggested_command: ""

# =========================================================================
# LEGACY DOC UNDERSTANDING PACK (for downstream PM Agent consumption)
# =========================================================================
document_meta:
  title: ""
  source_url: ""
  doc_type: "prd | planning | analysis | experiment | design | wiki | other"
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

# Per-image understanding (populated by multimodal LLM)
image_understanding:
  - evidence_id: ""
    asset_path_or_url: ""
    asset_type: "screenshot | diagram | whiteboard | chart | other"
    summary: ""
    extracted_entities: []
    workflow_or_relationships: []
    product_implications: []
    uncertainties: []

# Per-table understanding
table_understanding:
  - evidence_id: ""
    table_name: ""
    columns: []
    semantic_summary: ""
    important_rows: []
    product_implications: []

# Embedded sheet understanding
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
    summary: ""
    gap: ""
    supports: []

extraction_gaps:
  - gap: ""
    source_location: ""
    source_type: "image | whiteboard | comment | comment_image | Feishu comments API | other"
    impact_level: "critical | useful | decorative | unknown"
    impact: ""
    suggested_fix: ""

# =========================================================================
# STRUCTURED BLOCKS (new in v3)
# =========================================================================
blocks:
  - type: "heading|paragraph|callout|table|grid|whiteboard|image|code_block|unordered_list|ordered_list|divider|citation|checkbox|bookmark"
    id: ""              # Feishu block ID (for deep-linking)
    text: ""            # Text content (for text-type blocks)
    has_bold: false

    # heading-specific
    level: 1-5

    # callout-specific
    emoji: ""
    background_color: ""
    border_color: ""
    semantic: "warning|note|positive|info|highlight|neutral"
    children: []        # Recursive blocks

    # table-specific
    headers:
      - text: ""
        background_color: ""
        colspan: "1"
    rows:
      - - text: ""
          background_color: ""
          colspan: "1"

    # grid-specific
    columns:
      - width_ratio: "0.5"
        blocks: []      # Recursive blocks

    # whiteboard-specific
    token: ""
    structure:
      status: "ok|unavailable"
      node_count: 0
      connector_count: 0
      text_chain: ""
      needs_multimodal: true
      nodes:
        - id: ""
          shape: "ellipse|round_rect|diamond|unknown"
          text: ""
          fill_color: ""
          border_color: ""
      connectors:
        - id: ""
          from: ""
          to: ""
          shape: "curve|straight|elbow"

    # image-specific
    src: ""
    name: ""
    width: ""
    height: ""
    caption: ""
    needs_multimodal: true
    needs_retry: false
    impact_level: "critical|useful|decorative|unknown"
    multimodal_understanding: ""
    multimodal_error: ""

    # code_block-specific
    language: ""
    code: ""

    # list-specific
    items: []

    # citation-specific
    cite_type: "doc|user"
    doc_id: ""
    user_id: ""
    user_name: ""
    title: ""
    file_type: ""

    # checkbox-specific
    done: false

    # bookmark-specific
    href: ""
```

Keep the pack compact for runtime loading. Store raw exports, full table dumps, and media files separately, referenced by `evidence_id`.

Comments are first-class context. Review comments often contain owner decisions, metric definitions, ID mappings, unresolved questions, and screenshots that are not present in the document body. Downstream PRD Writer / Judge / Distiller steps must inspect `comments.items[]` and `comments.extraction_gaps[]` before declaring a document review-ready.
