"""Strumenti per interrogare la YouTube Data API."""

from __future__ import annotations

import json
from typing import Any, Dict

import requests

from .config import (
    GOOGLE_API_KEY,
    YOUTUBE_SEARCH_API_URL,
    YOUTUBE_SEARCH_DEFAULT_MAX_RESULTS,
)


def _ensure_credentials() -> None:
    """Verifica che la API key sia configurata."""

    if not GOOGLE_API_KEY:
        raise RuntimeError(
            "GOOGLE_API_KEY deve essere impostata nel .env"
        )


def _coerce_plan(plan: str) -> Dict[str, Any]:
    """Parsa il piano JSON creato dal primo agente."""

    try:
        data = json.loads(plan)
        if not isinstance(data, dict):
            raise ValueError
        return data
    except Exception as err:
        raise ValueError(f"Piano di ricerca non valido: {err}") from err


def _build_query_params(plan: Dict[str, Any]) -> Dict[str, Any]:
    """Mappa le chiavi del piano sui parametri della YouTube Search API."""

    q = plan.get("q") or plan.get("text")
    if not q:
        raise ValueError("Il piano deve contenere la chiave 'q' o 'text' con la query da eseguire")

    params: Dict[str, Any] = {
        "key": GOOGLE_API_KEY,
        "part": "snippet",
        "q": q,
        "maxResults": min(int(plan.get("maxResults", YOUTUBE_SEARCH_DEFAULT_MAX_RESULTS)), 50),
        "type": plan.get("type", "video"),
    }

    # Optional parameters
    if "channelId" in plan:
        params["channelId"] = plan["channelId"]
    if "channelType" in plan:
        params["channelType"] = plan["channelType"]
    if "eventType" in plan:
        params["eventType"] = plan["eventType"]
    if "location" in plan and "locationRadius" in plan:
        params["location"] = plan["location"]
        params["locationRadius"] = plan["locationRadius"]
    if "order" in plan:
        params["order"] = plan["order"]
    if "pageToken" in plan:
        params["pageToken"] = plan["pageToken"]
    if "publishedAfter" in plan:
        params["publishedAfter"] = plan["publishedAfter"]
    if "publishedBefore" in plan:
        params["publishedBefore"] = plan["publishedBefore"]
    if "regionCode" in plan:
        params["regionCode"] = plan["regionCode"]
    if "relevanceLanguage" in plan:
        params["relevanceLanguage"] = plan["relevanceLanguage"]
    if "safeSearch" in plan:
        params["safeSearch"] = plan["safeSearch"]
    if "topicId" in plan:
        params["topicId"] = plan["topicId"]
    if "videoCaption" in plan:
        params["videoCaption"] = plan["videoCaption"]
    if "videoCategoryId" in plan:
        params["videoCategoryId"] = plan["videoCategoryId"]
    if "videoDefinition" in plan:
        params["videoDefinition"] = plan["videoDefinition"]
    if "videoDimension" in plan:
        params["videoDimension"] = plan["videoDimension"]
    if "videoDuration" in plan:
        params["videoDuration"] = plan["videoDuration"]
    if "videoEmbeddable" in plan:
        params["videoEmbeddable"] = plan["videoEmbeddable"]
    if "videoLicense" in plan:
        params["videoLicense"] = plan["videoLicense"]
    if "videoPaidProductPlacement" in plan:
        params["videoPaidProductPlacement"] = plan["videoPaidProductPlacement"]
    if "videoSyndicated" in plan:
        params["videoSyndicated"] = plan["videoSyndicated"]
    if "videoType" in plan:
        params["videoType"] = plan["videoType"]

    return params


def _simplify_items(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Riduce la risposta dell'API ai campi essenziali."""

    page_info = payload.get("pageInfo", {})
    items = payload.get("items", []) or []
    simplified = []

    for item in items:
        id_info = item.get("id", {})
        snippet = item.get("snippet", {})
        
        # Determine ID based on type
        resource_id = id_info.get("videoId") or id_info.get("channelId") or id_info.get("playlistId")
        
        simplified.append({
            "id": resource_id,
            "type": id_info.get("kind"),
            "publishedAt": snippet.get("publishedAt"),
            "channelId": snippet.get("channelId"),
            "title": snippet.get("title"),
            "description": snippet.get("description"),
            "channelTitle": snippet.get("channelTitle"),
            "liveBroadcastContent": snippet.get("liveBroadcastContent"),
        })

    return {
        "totalResults": page_info.get("totalResults"),
        "resultsPerPage": page_info.get("resultsPerPage"),
        "nextPageToken": payload.get("nextPageToken"),
        "prevPageToken": payload.get("prevPageToken"),
        "items": simplified,
    }


def run_youtube_search(plan: str) -> str:
    """Esegue una ricerca YouTube usando il piano fornito."""

    _ensure_credentials()
    plan_data = _coerce_plan(plan)
    params = _build_query_params(plan_data)

    response = requests.get(YOUTUBE_SEARCH_API_URL, params=params, timeout=30)
    if not response.ok:
        error_msg = f"YouTube API Error: {response.status_code} - {response.text}"
        print(error_msg)
    response.raise_for_status()

    simplified = _simplify_items(response.json())
    simplified["query"] = params.get("q")
    return json.dumps(simplified, ensure_ascii=False)


__all__ = ["run_youtube_search"]
