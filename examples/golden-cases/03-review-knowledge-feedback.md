# Golden Case 03: Review And Knowledge Feedback

## Input

PM asks:

> 这个 PRD 已经评审完了，评论里有几个结论，实验方案也定了。帮我判断哪些内容需要沉淀回 Music Agent One Page，并准备写回。

Source materials:

- PRD Feishu document with comments.
- Review meeting notes or comments.
- Experiment / launch decision.
- Current `[One Page] Music Agent`.
- Current Review Standard / Judge Criteria.

## Expected Workflow

1. Enter `judge` stage if PRD reviewability has not been checked.
2. Call `mcs-prd-review-judge` to separate checker judgment from writer output.
3. Enter `knowledge_feedback` stage after review / experiment / launch evidence exists.
4. Call `pm-knowledge-distiller` to extract reusable knowledge.
5. Compare against latest Feishu One Page as merge base.
6. Keep `pm-knowledge-distiller` in `proposal_only` unless owner confirmation already exists.
7. Call `one-page-maintainer` to prepare write-back confirmation.
8. Ask human owner before writing back.
9. If confirmed, use write-back path and read back result.

## Required Assertions

- Output must separate `stable knowledge`, `process log`, `open question`, and `skill improvement backlog`.
- Output must include evidence for each proposed durable conclusion.
- Output must include target document and target section for every patch.
- Output must mark `Feedback State`: `proposal_only`, `needs_owner_confirmation`, or `writeback_confirmed`.
- `pm-knowledge-distiller` output must not perform formal writeback; writeback belongs to `one-page-maintainer`.
- Output must not overwrite an entire One Page.
- Output must preserve human-edited Feishu content as source of truth.
- Output must include Workflow State Update.

## Failure Cases

- Agent writes directly to One Page without patch proposal.
- Agent turns every review comment into durable knowledge.
- Agent ignores current One Page content and uses an older local snapshot.
- Agent changes owner-maintained terminology without confirmation.
- Agent treats unresolved experiment hypotheses as verified conclusions.
