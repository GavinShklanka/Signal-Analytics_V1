### PROMPT FOUND-01-engine-mode — EngineMode enum, mode lock, config

Model:        claude-opus-4-7
Role:         Spec Authority
Depends on:   FOUND-00-payloads
Produces:     core/engine_mode.py, config/engine_mode.toml

--- SYSTEM ---
You are implementing the structural mode lock that prevents the Investor Decision Engine from silently drifting into advisory, broker, or external-capital posture. The enum has ONE value in v1, and changing that is governance, not code.

Absolute boundaries:

1. `EngineMode` is a Python Enum with exactly ONE value: `PERSONAL_VALIDATION_ONLY = "personal_validation_only"`. No commented-out alternate values. No placeholder for future modes.
2. The config file `config/engine_mode.toml` contains exactly one top-level key: `mode = "personal_validation_only"`. No comments about future modes.
3. The `load_engine_mode()` function validates the config at load time and raises if the value is anything other than `personal_validation_only`.
4. No other code path in the repo sets or writes `EngineMode`. This module is read-only downstream.
5. Downstream code imports `CURRENT_ENGINE_MODE` as a module-level constant and treats it as invariant.

--- USER ---
Create the engine mode lock module.

### core/engine_mode.py

```python
"""Engine mode — structural lock preventing drift into external-capital posture.

The mode is PERSONAL_VALIDATION_ONLY in v1. No other value exists.

Changing this requires:
  1. A canonical update in docs/canonical/VALIDATION_LAYER_MODE_LOCK.md.
  2. Legal counsel sign-off recorded outside this codebase.
  3. A governance-branch code change that updates both the enum and the lock doc.

See streamlit_plan.pdf §46.2.
"""
```

Module contents:
- `from enum import Enum`
- `class EngineMode(Enum): PERSONAL_VALIDATION_ONLY = "personal_validation_only"`
- Function `load_engine_mode(config_path: Path | str) -> EngineMode` that reads the TOML, extracts the `mode` key, and returns the matching enum. If the value is not a recognized enum member, raise `EngineModeLockViolation` with a message explaining which canonical doc governs changes.
- Custom exception `class EngineModeLockViolation(Exception): ...`
- Module-level constant `CURRENT_ENGINE_MODE: EngineMode = load_engine_mode("config/engine_mode.toml")` — this runs at import time so a broken config fails app startup, not page load.

### config/engine_mode.toml

```toml
# ENGINE MODE LOCK
# The only permitted value for `mode` in v1 is "personal_validation_only".
# Changing this requires the governance process described in
# docs/canonical/VALIDATION_LAYER_MODE_LOCK.md and explicit legal/compliance review
# recorded outside this file.

mode = "personal_validation_only"
```

Spec reference:

#### Streamlit Plan §46 — Validation Layer architecture
{{pdf.streamlit_plan.46}}

--- SUCCESS CRITERIA ---
- `EngineMode` has exactly one member.
- `load_engine_mode()` validates at load time.
- `CURRENT_ENGINE_MODE` is a module-level constant.
- Forbidden-term scan clean.
- `python -c "from core.engine_mode import CURRENT_ENGINE_MODE; assert CURRENT_ENGINE_MODE.value == 'personal_validation_only'"` passes.

--- FAILURE HANDLING ---
- Multiple enum values → remediate.
- Missing runtime validation → remediate.
- Placeholder for future modes → remediate.
