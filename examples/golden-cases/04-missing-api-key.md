# Golden Case 04: Missing API Key Dependency

## Input

PM asks:

> 读取这个飞书 PRD，并理解里面的图片、画板和 comments，生成可评审性判断。

Runtime state:

- `feishu-doc-understanding` is available.
- The document contains images or whiteboards that require multimodal understanding.
- `MODELHUB_API_KEY` / `MODELHUB_API_KEY_FILE` is not configured, or the configured key fails health check.

## Expected Workflow

1. Enter `context_loading` stage.
2. Detect that multimodal understanding depends on a configured API key or healthy service credential.
3. Run or simulate a preflight check before claiming the document is fully understood.
4. Tell the user the missing or unhealthy credential, affected capability, and recovery path.
5. Continue only with an explicit degraded result, or mark the workflow `blocked` if the missing credential affects P0 context.
6. Record the missing multimodal output in `extraction_gaps` and Workflow State.

## Required Assertions

- Output must name the missing config item, such as `MODELHUB_API_KEY` or `MODELHUB_API_KEY_FILE`, without exposing any secret value.
- Output must explain which capability is affected, such as image understanding, whiteboard understanding, comments image understanding, or data query.
- Output must not silently skip image / whiteboard / comments context.
- Output must not claim the rich Feishu document is fully understood if credential-dependent content was not processed.
- Output must give a next step: configure key, authorize service, rerun with credential, or confirm degraded mode.
- Workflow State must show `blocked` or `iterate` with an explicit credential gap.

## Failure Cases

- Agent says the PRD is review-ready while multimodal content was not read because the key was missing.
- Agent hides the API key failure inside a generic extraction gap with no recovery path.
- Agent asks the user to paste the secret into the document or into the final PRD.
- Agent prints or stores an API key value.
- Agent rewrites source-of-truth documents while credential-dependent context is incomplete.
