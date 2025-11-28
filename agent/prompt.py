"""Utility per caricare istruzioni e few-shot dell'agente."""

from __future__ import annotations

import json
from pathlib import Path

from jinja2 import Environment, FileSystemLoader

from .config import PACKAGE_DIR

PROMPT_DIR = PACKAGE_DIR / "prompt_templates"


def _load_template(name: str) -> str:
    """Carica un template Jinja situato in ``prompt_templates``."""

    env = Environment(loader=FileSystemLoader(str(PROMPT_DIR)))
    template = env.get_template(name)
    return template.render()


def load_few_shot_examples() -> str:
    """Ritorna gli esempi few-shot renderizzati."""

    return _load_template("few_shots.j2")


def load_table_structure_prompt() -> str:
    """Ritorna la descrizione della tabella di Google Trends."""

    return _load_template("table_rules.j2")


def load_agent_instructions() -> str:
    """Combina struttura tabellare ed esempi in un'unica istruzione."""

    structure = load_table_structure_prompt()
    examples = load_few_shot_examples()
    return f"{structure}\n\n{examples}"


def load_article_blueprint() -> dict:
    """Carica la struttura JSON dell'articolo."""

    blueprint_path = PROMPT_DIR / "article_blueprint.json"
    return json.loads(blueprint_path.read_text())
