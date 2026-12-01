"""Prompt templates live as reviewable .md files in src/prompts/, not inlined in Python, so
they can be diffed/versioned independently of node logic. This loader renders them with Jinja2."""

from functools import lru_cache
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined

_PROMPTS_DIR = Path(__file__).resolve().parent.parent / "prompts"


@lru_cache
def _env() -> Environment:
    return Environment(
        loader=FileSystemLoader(str(_PROMPTS_DIR)),
        undefined=StrictUndefined,
        trim_blocks=True,
        lstrip_blocks=True,
    )


def render_prompt(template_name: str, **kwargs) -> str:
    """`template_name` without extension, e.g. render_prompt('topic_classifier', text=...)."""
    template = _env().get_template(f"{template_name}.md")
    return template.render(**kwargs)
