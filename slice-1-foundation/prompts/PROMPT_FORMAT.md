# Master Prompt Format

Every prompt file under `prompts/` follows this exact shape. The orchestrator's `PromptRunner._split_system_user` depends on the `--- SYSTEM ---` and `--- USER ---` delimiters.

```
### PROMPT <ID> — <short name>

Model:        claude-opus-4-7
Role:         Spec Authority | Executor | QA Director
Depends on:   <comma-separated prompt IDs; use () if none>
Produces:     <comma-separated file paths>

--- CONTENT PRESERVATION ---
(optional; ONLY for prompts that edit an existing file)
Preserve:
  - [specific elements, blocks, KPIs, components, tabs that must survive]
Reject:
  - Deletion of any preserved element
  - "Reduce" interpreted as removal rather than tightening

--- SYSTEM ---
<Opus 4.7's role + absolute boundaries + output contract>

Absolute boundaries:
1. <rule>
2. <rule>
...

Output contract: file blocks only. No prose outside blocks.

--- USER ---
<The task, with explicit file-by-file specification>

Spec references (injected at runtime via {{pdf.<doc>.<section>}}):
#### <section title>
{{pdf.<doc>.<section>}}

--- SUCCESS CRITERIA ---
- <testable condition 1>
- <testable condition 2>
...

--- FAILURE HANDLING ---
- <drift pattern> → remediate
- <drift pattern> → remediate
```

## Opus 4.7 output contract

The model's response must contain:

1. Zero or more file blocks of the form:
   ````
   ```file path=relative/path/from/repo/root.py
   <file content — no markdown fences, no prose>
   ```
   ````

2. Exactly one summary block at the end:
   ````
   ```summary
   - Files written: N
   - Boundaries respected: [what was NOT done]
   - Tests added: [names]
   - Notes for downstream prompts: [1-3 sentences]
   ```
   ````

No prose outside these blocks. The parser in `dispatch/prompt_runner.py` is strict — anything outside a fenced block is discarded. If Opus emits no parseable blocks, the runner raises and triggers a retry.

## PDF section injection

The orchestrator loads extracted PDFs and indexes them by section. Prompt files reference sections via `{{pdf.<doc>.<section>}}` placeholders. At runtime, these are replaced with the full text of that section before the prompt reaches Opus.

Available doc keys:
- `streamlit_plan` — §1 through §54 of `investor_decision_engine_streamlit_plan.pdf`
- `dashboard_preview` — §1 through §10 of `investor_decision_engine_dashboard_preview.pdf`
- `dispatch_handoff` — governance filing context (usually not needed for runtime prompts)

If a section is missing (e.g. typo in the section number), the placeholder is replaced with `[PDF SECTION NOT FOUND: <key>]` and the prompt still runs — but Opus will likely drift on that part of the task and the validator will catch it.

## Validator contract

After Opus writes files, the validator suite runs:

1. Forbidden-term scan over the written files
2. Import graph check (scoring/ cannot import qualitative/microstructure; components/ cannot read st.session_state)
3. Component rule enforcement
4. ScorePayload integrity (no composite field, no composite method)

Any violation triggers one remediation pass. The remediation prompt appends the specific drift evidence ("Line 47 of X contains forbidden term Y") and asks Opus to regenerate only the offending files. After 3 failed attempts total (initial + 2 retries + 1 remediation), the orchestrator hard-fails and writes `.dispatch_state.json` with the specific failure for human review.

## Dependencies

`depends_on` values are prompt IDs. The orchestrator topologically sorts the manifest and runs in dependency order. A prompt blocked by an incomplete dep is skipped with a clear message; the orchestrator exits non-zero so the pipeline fails loudly.

Slice-scoped runs (`--slice 1`) topologically sort within the slice. Running `--slice 3` without having run `--slice 1` and `--slice 2` first will error because slice-3 prompts depend on slice-1 and slice-2 outputs.

## Resume

State lives in `.dispatch_state.json`. Each prompt outcome is recorded (successful / failed, files produced, summary, issues). `run --resume` skips successful prompts. If a prompt is marked failed, it is re-run on resume.

To force a prompt to re-run even if successful, manually delete its entry from `.dispatch_state.json`.
