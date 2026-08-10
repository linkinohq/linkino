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
    SearchResult(
        title="Menswear Channel",
        platform="telegram",
        url="https://example.com/menswear",
        score=92.0,
    ),
    SearchResult(
        title="Mens Fashion",
        platform="rubika",
        url="https://example.com/mens-fashion",
        score=87.0,
    ),
    SearchResult(
        title="Mens Clothing Shop",
        platform="telegram",
        url="https://example.com/mens-shop",
        score=81.0,
    ),
]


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
    query = q.strip().lower()

    results = []

    for channel in CHANNELS:
        if query in channel.title.lower():
            results.append(channel)

    results.sort(key=lambda item: item.score, reverse=True)

    return SearchResponse(
        query=q,
        total=len(results),
        results=results,
    )