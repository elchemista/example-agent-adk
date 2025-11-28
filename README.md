# YouTube Blog Agent

Questo progetto implementa un agente AI che cerca video su YouTube basati su una richiesta dell'utente e scrive automaticamente un blog post riassuntivo.

## Come funziona

L'agente opera in tre passaggi sequenziali:
1.  **Pianificazione**: Analizza la richiesta dell'utente e genera un piano di ricerca ottimizzato per l'API di YouTube.
2.  **Ricerca**: Esegue la ricerca su YouTube utilizzando i parametri definiti (query, data, ordinamento, ecc.) e recupera i dettagli dei video (titoli, descrizioni, canali).
3.  **Scrittura**: Utilizza le informazioni raccolte per scrivere un articolo di blog strutturato e coinvolgente in formato Markdown.

## Prerequisiti

*   Python 3.10 o superiore.
*   [uv](https://github.com/astral-sh/uv) (raccomandato per la gestione delle dipendenze) o pip.
*   Una **Google API Key** valida.

### Configurazione API Key

Per far funzionare l'agente, hai bisogno di una API Key di Google con l'accesso abilitato alla **YouTube Data API v3**.

1.  Vai sulla [Google Cloud Console](https://console.cloud.google.com/apis/credentials).
2.  Crea un nuovo progetto (o usane uno esistente).
3.  Vai su **API e servizi** > **Libreria**.
4.  Cerca "YouTube Data API v3" e clicca su **Abilita**.
5.  Vai su **API e servizi** > **Credenziali**.
6.  Clicca su **Crea credenziali** > **Chiave API**.
7.  Copia la chiave generata.

## Installazione

1.  Clona questo repository.
2.  Installa le dipendenze. Se usi `uv`:
    ```bash
    uv sync
    ```
    Altrimenti con pip:
    ```bash
    pip install -r requirements.txt
    ```

## Configurazione (.env)

Devi creare un file chiamato `.env` nella cartella principale del progetto per configurare le tue chiavi.

1.  Crea un file `.env`.
2.  Aggiungi le seguenti variabili:

```env
# La tua chiave API di Google (Obbligatoria)
GOOGLE_API_KEY=la_tua_chiave_api_qui

# (Opzionale) Modello da usare per l'agente
MODEL_AGENT=gemini-2.0-pro-exp

# (Opzionale) Modello da usare per i tool (più veloce/economico)
MODEL_TOOL=gemini-2.0-flash-exp
```

Assicurati che `GOOGLE_API_KEY` sia impostata correttamente.

## Esecuzione

Per avviare l'agente, esegui il comando:

```bash
uv run main.py
```

Oppure se usi python direttamente:

```bash
python main.py
```

Segui le istruzioni a schermo e inserisci l'argomento su cui vuoi cercare video (es. "recensioni iphone 15", "tutorial python", "news calcio").

L'agente genererà un file Markdown nella cartella `posts/` con il blog post completato.