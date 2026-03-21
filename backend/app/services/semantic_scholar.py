import asyncio
import logging
import random

import httpx

from app.config import settings
from app.models.schemas import Author, Paper

logger = logging.getLogger(__name__)

SEARCH_FIELDS = "paperId,title,abstract,authors,year,citationCount,url,externalIds"
MAX_RETRIES = 6
BASE_DELAY = 2.0
MAX_DELAY = 60.0


async def search_papers(topic: str, limit: int = 5) -> list[Paper]:
    url = f"{settings.semantic_scholar_base_url}/paper/search"
    params = {
        "query": topic,
        "limit": limit,
        "fields": SEARCH_FIELDS,
    }

    headers = {}
    if settings.semantic_scholar_api_key:
        headers["x-api-key"] = settings.semantic_scholar_api_key

    async with httpx.AsyncClient(timeout=30.0, headers=headers) as client:
        for attempt in range(MAX_RETRIES):
            resp = await client.get(url, params=params)
            if resp.status_code == 429:
                delay = min(BASE_DELAY * (2 ** attempt) + random.uniform(0, 1), MAX_DELAY)
                logger.warning(
                    "Semantic Scholar rate limited (429), retry %d/%d in %.1fs...",
                    attempt + 1, MAX_RETRIES, delay,
                )
                await asyncio.sleep(delay)
                continue
            resp.raise_for_status()
            break
        else:
            resp.raise_for_status()

        data = resp.json()

    papers: list[Paper] = []
    for item in data.get("data", []):
        authors = [
            Author(name=a.get("name", "Unknown"), author_id=a.get("authorId"))
            for a in (item.get("authors") or [])
        ]

        arxiv_url = None
        external_ids = item.get("externalIds") or {}
        if "ArXiv" in external_ids:
            arxiv_url = f"https://arxiv.org/abs/{external_ids['ArXiv']}"

        paper = Paper(
            semantic_scholar_id=item.get("paperId"),
            title=item.get("title", "Untitled"),
            authors=authors,
            year=item.get("year"),
            abstract=item.get("abstract"),
            url=arxiv_url or item.get("url"),
            citation_count=item.get("citationCount"),
        )
        papers.append(paper)

    return papers
