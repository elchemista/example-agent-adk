"""Definizione dell'agente sequenziale per YouTube Blog."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any, Dict

from google.adk.agents import LlmAgent, SequentialAgent

from .config import MODEL_AGENT, MODEL_TOOL, MODEL_WRITER, POSTS_DIR
from .prompt import load_agent_instructions, load_article_blueprint
from .tools import run_youtube_search


def _build_youtube_plan_agent(instruction: str) -> LlmAgent:
    # Costruiamo l'agente che trasforma la richiesta utente in un piano JSON per la ricerca YouTube
    return LlmAgent(
        name="YouTubePlanGenerator",
        model=MODEL_AGENT,
        instruction=instruction,
        description="Produce un breve piano JSON con query e parametri per YouTube Data API.",
        output_key="search_plan",
    )


def _build_youtube_executor() -> LlmAgent:
    # Questo agente prende il piano e richiama la YouTube Data API
    return LlmAgent(
        name="YouTubeSearchExecutor",
        model=MODEL_TOOL,
        instruction=(
            "Ricevi nel messaggio utente un piano JSON per la ricerca (campi: q, maxResults, ecc.). "
            "Chiama la tool function run_youtube_search passando ESATTAMENTE quel piano come input. "
            "Leggi la risposta della tool e riassumi i risultati principali (titolo, descrizione, canale)."
        ),
        tools=[run_youtube_search],
        description="Chiama l'API YouTube Data e sintetizza i risultati.",
        output_key="search_results",
    )


def _build_blog_writer(blueprint: Dict[str, Any]) -> LlmAgent:
    # Lo scrittore usa i dati per creare un articolo seguendo il blueprint
    return LlmAgent(
        name="YouTubeBlogWriter",
        model=MODEL_WRITER,
        instruction=(
            "Ricevi nel messaggio utente dei risultati di ricerca video formattati in JSON/testo. "
            "Scrivi un blog post seguendo il blueprint memorizzato (tone, sections). "
            "Basati su titoli e descrizioni dei video per creare il contenuto. "
            "Cita i canali e includi link ai video se disponibili."
        ),
        description="Crea un blog post leggibile partendo dai video trovati.",
        output_key="article_markdown",
    )


@dataclass
class YouTubeAgentBuilder:
    """Helper per creare l'agente sequenziale."""

    def build(self) -> SequentialAgent:
        # Carichiamo istruzioni dinamiche e blueprint per l'articolo
        instruction = load_agent_instructions()
        blueprint = load_article_blueprint()

        return SequentialAgent(
            name="YouTubeBlogAgent",
            description="Pipeline a tre step: piano ricerca YouTube, esecuzione ricerca, scrittura blog.",
            sub_agents=[
                _build_youtube_plan_agent(instruction),
                _build_youtube_executor(),
                _build_blog_writer(blueprint),
            ],
        )


def build_youtube_agent() -> SequentialAgent:
    """API pubblica per creare l'agente."""

    return YouTubeAgentBuilder().build()


def save_article_to_file(article_markdown: str) -> str:
    """Salva l'articolo generato in un file Markdown e ritorna il percorso."""

    POSTS_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.utcnow().strftime("%Y%m%d-%H%M%S")
    file_path = POSTS_DIR / f"youtube-post-{timestamp}.md"
    file_path.write_text(article_markdown, encoding="utf-8")
    return str(file_path)
