"""CLI per eseguire l'agente basato su YouTube Data API."""

import asyncio

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from agent import save_article_to_file
from agent.agent import (
    _build_youtube_plan_agent,
    _build_youtube_executor,
    _build_blog_writer,
)
from agent.prompt import load_agent_instructions, load_article_blueprint


async def run_agent_step(runner: Runner, session_id: str, input_text: str) -> str:
    """Esegue un passo dell'agente e ritorna il testo della risposta finale."""
    
    user_content = types.Content(role='user', parts=[types.Part(text=input_text)])
    final_text = ""

    async for event in runner.run_async(
        user_id="local_user",
        session_id=session_id,
        new_message=user_content
    ):
        # Catturiamo la risposta finale
        if event.is_final_response() and event.content and event.content.parts:
            final_text = event.content.parts[0].text

    return final_text


async def main() -> None:
    # Carichiamo le risorse
    instruction = load_agent_instructions()
    blueprint = load_article_blueprint()

    # Creiamo gli agenti
    plan_agent = _build_youtube_plan_agent(instruction)
    search_agent = _build_youtube_executor()
    writer_agent = _build_blog_writer(blueprint)

    # Servizio di sessione in memoria
    session_service = InMemorySessionService()

    # Creiamo i runner per ogni agente
    # Usiamo sessioni separate per isolare i contesti di ogni step sequenziale
    plan_runner = Runner(agent=plan_agent, app_name="agents", session_service=session_service)
    search_runner = Runner(agent=search_agent, app_name="agents", session_service=session_service)
    writer_runner = Runner(agent=writer_agent, app_name="agents", session_service=session_service)

    # Creiamo le sessioni
    await session_service.create_session(app_name="agents", user_id="local_user", session_id="sess_plan")
    await session_service.create_session(app_name="agents", user_id="local_user", session_id="sess_search")
    await session_service.create_session(app_name="agents", user_id="local_user", session_id="sess_writer")

    # Input utente
    user_query = input("Inserisci la tua richiesta per il blog post video: ")

    print("\n[1/3] Generazione piano di ricerca YouTube...")
    search_plan = await run_agent_step(plan_runner, "sess_plan", user_query)
    
    if not search_plan:
        print("[ERRORE] Piano di ricerca non generato.")
        return
    print(f"Piano: {search_plan[:100]}...")

    print("\n[2/3] Esecuzione ricerca YouTube...")
    # Iniettiamo il piano nello stato della sessione di ricerca
    search_session = await session_service.get_session(app_name="agents", user_id="local_user", session_id="sess_search")
    search_session.state["search_plan"] = search_plan

    # Passiamo il piano come stringa
    search_results = await run_agent_step(search_runner, "sess_search", search_plan)
    
    if not search_results:
        print("[ERRORE] Nessun risultato di ricerca.")
        return
    print(f"Trovati risultati: {search_results[:100]}...")

    print("\n[3/3] Scrittura blog post...")
    # Iniettiamo i risultati nello stato della sessione di scrittura
    writer_session = await session_service.get_session(app_name="agents", user_id="local_user", session_id="sess_writer")
    writer_session.state["search_results"] = search_results

    article = await run_agent_step(writer_runner, "sess_writer", search_results)
    
    if article:
        file_path = save_article_to_file(article)
        print("\n=== BLOG POST GENERATO ===\n")
        print(article)
        print(f"\n=== Salvato in: {file_path} ===\n")
    else:
        print("\n[ERRORE] Nessun articolo generato.\n")


if __name__ == "__main__":
    asyncio.run(main())
