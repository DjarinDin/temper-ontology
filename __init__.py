"""Temper ontology plugin.

Loads a structured YAML ontology and injects it verbatim into every new agent
session's system prompt, after the memory block. The point is not retrieval or
similarity search: the ontology is always present, in full, so every agent
session starts from the same definitions.

The ontology file path is resolved in this order:

1. ``TEMPER_ONTOLOGY_PATH`` environment variable, if set.
2. ``~/.hermes/memories/ONTOLOGY.yaml`` (the default).

Edit the YAML freely; the plugin re-reads it on the next session. No restart,
no rebuild. The plugin is a thin loader on purpose: the value is the schema and
the definitions, not the code.
"""

from __future__ import annotations

import logging
import os
from pathlib import Path

import yaml

logger = logging.getLogger(__name__)

_DEFAULT_ONTOLOGY = Path.home() / ".hermes" / "memories" / "ONTOLOGY.yaml"
_SECTION_ID = "temper-ontology"
_MAX_CHARS = 8000


def _ontology_path() -> Path:
    """Resolve the ontology file path from the environment, else the default."""
    env = os.environ.get("TEMPER_ONTOLOGY_PATH", "").strip()
    return Path(env).expanduser() if env else _DEFAULT_ONTOLOGY


def _load_ontology() -> dict:
    """Load the ontology file. Returns an empty dict if missing or malformed."""
    path = _ontology_path()
    if not path.exists():
        logger.debug("Ontology file not found at %s", path)
        return {}
    try:
        with open(path, encoding="utf-8") as fh:
            data = yaml.safe_load(fh)
        return data if isinstance(data, dict) else {}
    except Exception as exc:  # a malformed ontology must never break the session
        logger.warning("Failed to load ontology from %s: %s", path, exc)
        return {}


def _format(ontology: dict) -> str:
    """Render the ontology as a compact, structured prompt block."""
    if not ontology:
        return ""

    lines = ["<ontology>", ""]
    for domain, params in ontology.items():
        if not isinstance(params, dict):
            continue
        lines.append(f"[{domain}]")
        for param_name, param_def in params.items():
            if isinstance(param_def, dict):
                for field, value in param_def.items():
                    if isinstance(value, list):
                        lines.append(f"  {param_name}.{field}:")
                        for item in value:
                            lines.append(f"    - {item}")
                    else:
                        lines.append(f"  {param_name}.{field}: {value}")
            else:
                lines.append(f"  {param_name}: {param_def}")
        lines.append("")
    lines.append("</ontology>")
    return "\n".join(lines)


def register(ctx):
    """Register the ontology as a system-prompt section."""
    content = _format(_load_ontology())
    if not content:
        logger.info("No ontology loaded; temper-ontology injects nothing.")
        return

    ctx.register_system_prompt_section(
        id=_SECTION_ID,
        content=content,
        position="after_memory",
        max_chars=_MAX_CHARS,
    )
    logger.info("temper-ontology registered a %d-char section.", len(content))