# Feishu XML Block Syntax Reference

This guide documents the Feishu XML block types used by `feishu2structured.py` (parsing) and `structured2feishu.py` (generation).

## Block Types

### Text Blocks

| Tag | Usage | Key Attributes |
|-----|-------|---------------|
| `<title>` | Document title (unique) | `align` |
| `<h1>`–`<h9>` | Headings | `align` |
| `<p>` | Paragraph | `align` |
| `<ul>/<ol>/<li>` | Lists | `seq="auto"` for ordered |

### Container Blocks

| Tag | Usage | Key Attributes |
|-----|-------|---------------|
| `<callout>` | Highlighted box | `emoji`, `background-color`, `border-color` |
| `<grid>/<column>` | Multi-column layout | `width-ratio` (sum = 1) |
| `<table>/<thead>/<tbody>/<tr>/<th>/<td>` | Table | `background-color`, `colspan`, `rowspan` |
| `<pre>/<code>` | Code block | `lang`, `caption` |

### Media Blocks

| Tag | Usage | Key Attributes |
|-----|-------|---------------|
| `<img>` | Image | `src`, `width`, `height`, `caption`, `name` |
| `<whiteboard>` | Embedded whiteboard | `type`: `blank` / `mermaid` / `plantuml` / `svg`, `token` |
| `<source>` | File attachment | `name` |

### Inline Elements

| Tag | Usage | Key Attributes |
|-----|-------|---------------|
| `<cite type="user">` | @mention user | `user-id`, `user-name` |
| `<cite type="doc">` | @mention document | `doc-id`, `title`, `file-type` |
| `<a type="url-preview">` | Link preview card | `href` |
| `<bookmark>` | Bookmark link | `name`, `href` |
| `<button>` | Action button | `action`, `src`, `background-color` |
| `<time>` | Reminder | `expire-time`, `notify-time`, `should-notify` |

### Rich Text

| Tag | Usage |
|-----|-------|
| `<b>` | Bold |
| `<em>` | Italic |
| `<u>` | Underline |
| `<del>` | Strikethrough |
| `<code>` | Inline code |
| `<span text-color="...">` | Colored text |
| `<span background-color="...">` | Highlighted text |

### Other

| Tag | Usage |
|-----|-------|
| `<hr/>` | Horizontal divider |
| `<checkbox done="true/false">` | Todo item |
| `<latex>` | Inline LaTeX formula |

## Color System

### Named Colors

**Base colors**: `red`, `orange`, `yellow`, `green`, `blue`, `purple`, `gray`

**Text color (`<span text-color>`)**: base colors only

**Background color (`<span background-color>`, `<th>/<td background-color>`)**: base colors + `light-{color}` + `medium-gray`

**Callout fill (`<callout background-color>`)**: `gray` + `light-{color}` + `medium-{color}`

**Callout border (`<callout border-color>`)**: base colors only

### Color Semantics

| Color | Semantic | Use For |
|-------|----------|---------|
| Red / `light-red` | Warning | Critical issues, risks, blockers |
| Orange / `light-orange` | Caution | Trade-offs, constraints |
| Yellow / `light-yellow` | Note | Important notes, tips |
| Green / `light-green` | Positive | Success, completion, good practices |
| Blue / `light-blue` | Info | Information, context, overview |
| Purple / `light-purple` | Highlight | Key takeaways, summaries |
| Gray / `light-gray` | Neutral | Background info, tables |

## Nesting Order

Inline styles must nest in this fixed order (outer → inner), with closing in strict reverse:

```
<a> → <b> → <em> → <del> → <u> → <code> → <span> → text
```

## Common Emoji

💡 (default) ✅ ❌ ⚠️ 📝 ❓ ❗ 👍 ❤️ 📌 🏁 ⭐ 🔄 🎯 ⚡ 🏛️ 📄 📥 📤 📈 🔍 ⚖️

## Structured JSON Block Schema

When converting to/from structured JSON, each block follows this schema:

```yaml
# Common fields
type: "heading|paragraph|callout|table|grid|whiteboard|image|code_block|unordered_list|ordered_list|divider|citation|checkbox|bookmark"
id: ""              # Feishu block ID (for deep linking)
text: ""            # Text content (for text blocks)
has_bold: false     # Whether text contains bold formatting

# Heading
level: 1-5

# Callout
emoji: "💡"
background_color: "light-blue"
border_color: "blue"
semantic: "warning|note|positive|info|highlight|neutral"
children: []        # Nested blocks

# Table
headers: [{"text": "", "background_color": ""}]
rows: [[{"text": "", "colspan": "1"}]]

# Grid
columns: [{"width_ratio": "0.5", "blocks": []}]

# Whiteboard
token: ""
structure:
  status: "ok|unavailable"
  node_count: 0
  connector_count: 0
  text_chain: ""
  nodes: [{"id": "", "shape": "", "text": "", "fill_color": "", "border_color": ""}]
  connectors: [{"id": "", "from": "", "to": "", "shape": ""}]

# Image
src: ""
name: ""
width: ""
height: ""
caption: ""
needs_multimodal: true
multimodal_understanding: ""  # Filled by multimodal LLM

# Code block
language: ""
caption: ""
code: ""

# Lists
items: ["item1", "item2"]

# Citation
cite_type: "doc|user"
doc_id: ""     # for doc citations
title: ""      # for doc citations
user_id: ""    # for user citations
user_name: ""  # for user citations
```
