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


@app.get("/")
def root():
    return {
        "message": "Hello Linkino",
        "status": "running"
    }


@app.get("/health")
def health():
    return {
        "status": "ok",
        "service": "linkino"
    }


@app.get("/search", response_model=SearchResponse)
def search(q: str):
    results = [
        SearchResult(
            title="نمونه کانال لباس مردانه",
            platform="telegram",
            url="https://example.com/channel",
            score=92.0
        )
    ]

    return SearchResponse(
        query=q,
        total=len(results),
        results=results
    )