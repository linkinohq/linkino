from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="Linkino API")


class SearchResult(BaseModel):
    title: str
    platform: str
    url: str
    score: float


class SearchResponse(BaseModel):
    query: str
    total: int
    results: list[SearchResult]


CHANNELS = [
    {
        "title": "Menswear Channel",
        "platform": "telegram",
        "url": "https://example.com/menswear",
        "base_score": 82.0,
    },
    {
        "title": "Mens Fashion",
        "platform": "rubika",
        "url": "https://example.com/mens-fashion",
        "base_score": 78.0,
    },
    {
        "title": "Mens Clothing Shop",
        "platform": "telegram",
        "url": "https://example.com/mens-shop",
        "base_score": 74.0,
    },
]


def calculate_score(query: str, title: str, base_score: float) -> float:
    query_lower = query.lower().strip()
    title_lower = title.lower().strip()

    if query_lower == title_lower:
        return min(base_score + 18, 100.0)

    if query_lower in title_lower:
        return min(base_score + 10, 100.0)

    query_words = query_lower.split()
    matched_words = 0

    for word in query_words:
        if word in title_lower:
            matched_words += 1

    if matched_words == len(query_words) and matched_words > 1:
        return min(base_score + 8, 100.0)

    if matched_words > 0:
        return min(base_score + 3, 100.0)

    return base_score


@app.get("/")
def root():
    return {
        "message": "Hello Linkino",
        "status": "running",
    }


@app.get("/health")
def health():
    return {
        "status": "ok",
        "service": "linkino",
    }


@app.get("/search", response_model=SearchResponse)
def search(q: str):
    query = q.strip()

    results = []

    for channel in CHANNELS:
        title_lower = channel["title"].lower()

        if query.lower() in title_lower or any(
            word in title_lower
            for word in query.lower().split()
        ):
            score = calculate_score(
                query,
                channel["title"],
                channel["base_score"],
            )

            results.append(
                SearchResult(
                    title=channel["title"],
                    platform=channel["platform"],
                    url=channel["url"],
                    score=score,
                )
            )

    results.sort(
        key=lambda item: item.score,
        reverse=True,
    )

    return SearchResponse(
        query=q,
        total=len(results),
        results=results,
    )