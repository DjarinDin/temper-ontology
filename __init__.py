"""Render the active Hermes profile's ontology for each new session."""

from __future__ import annotations

import logging
import os
from pathlib import Path

import yaml
from hermes_constants import get_hermes_home

logger = logging.getLogger(__name__)

_SECTION_ID = "temper-ontology"
_MAX_CHARS = 4_000


def _ontology_path() -> Path:
    """Resolve the ontology file path from the environment, else the default."""
    env = os.environ.get("TEMPER_ONTOLOGY_PATH", "").strip()
    return Path(env).expanduser() if env else get_hermes_home() / "memories" / "ONTOLOGY.yaml"


def _load_ontology() -> dict:
    """Load the ontology file. Returns an empty dict if missing or malformed."""
    path = _ontology_path()
    try:
        with path.open(encoding="utf-8") as fh:
            data = yaml.safe_load(fh)
    except FileNotFoundError:
        return {}
    except (OSError, UnicodeError, yaml.YAMLError) as exc:
        logger.warning("Cannot load ontology at %s (%s)", path, type(exc).__name__)
        return {}
    return data if isinstance(data, dict) else {}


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
    if len(lines) == 2:
        return ""
    lines.append("</ontology>")
    return "\n".join(lines)


def _render(_session_info) -> str:
    content = _format(_load_ontology())
    if len(content) > _MAX_CHARS:
        logger.warning("Skipping ontology (%d characters, limit %d)", len(content), _MAX_CHARS)
        return ""
    return content


def register(ctx):
    ctx.register_system_prompt_section(
        id=_SECTION_ID,
        content=_render,
        position="after_memory",
        max_chars=_MAX_CHARS,
    )
