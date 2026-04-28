from __future__ import annotations

import tomllib
from enum import Enum
from pathlib import Path

"""Engine mode — structural lock preventing drift into external-capital posture.

The mode is PERSONAL_VALIDATION_ONLY in v1. No other value exists.

Changing this requires:
  1. A canonical update in docs/canonical/VALIDATION_LAYER_MODE_LOCK.md.
  2. Legal counsel sign-off recorded outside this codebase.
  3. A governance-branch code change that updates both the enum and the lock doc.

See streamlit_plan.pdf §46.2.
"""

class EngineModeLockViolation(Exception):
    """Raised if the engine mode configuration contains anything other than the locked value."""
    pass

class EngineMode(Enum):
    PERSONAL_VALIDATION_ONLY = "personal_validation_only"

def load_engine_mode(config_path: Path | str = "config/engine_mode.toml") -> EngineMode:
    """Read the TOML configuration, enforcing that the mode strictly aligns with the Enum lock."""
    path = Path(config_path)
    if not path.is_absolute():
        # Resolve path relative to the runtime's build root (assuming this file is at core/engine_mode.py)
        # We find the grandparent directory so that runtime config loading isn't path-dependent.
        repo_root = Path(__file__).resolve().parent.parent
        path = repo_root / path

    if not path.exists():
        raise EngineModeLockViolation(f"Config path {path} not found. Ensure the config file exists.")

    try:
        with open(path, "rb") as f:
            data = tomllib.load(f)
    except Exception as e:
        raise EngineModeLockViolation(f"Failed to parse {path} as valid TOML: {e}")

    if "mode" not in data:
        raise EngineModeLockViolation("'mode' key missing from engine_mode.toml.")

    mode_val = data["mode"]
    
    try:
        return EngineMode(mode_val)
    except ValueError:
        raise EngineModeLockViolation(
            f"Invalid engine mode '{mode_val}'. The only permitted mode is 'personal_validation_only'. "
            "See docs/canonical/VALIDATION_LAYER_MODE_LOCK.md for governance steps required to change this."
        )

# Module-level constant loaded at startup to enforce structural locking immediately
CURRENT_ENGINE_MODE: EngineMode = load_engine_mode("config/engine_mode.toml")
