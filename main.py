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
        "title": "لباس مردانه شیک",
        "platform": "telegram",
        "url": "https://example.com/menswear",
        "keywords": ["لباس مردانه", "پوشاک مردانه", "پوشاک آقایان"],
        "base_score": 85.0,
    },
    {
        "title": "پوشاک مردانه",
        "platform": "rubika",
        "url": "https://example.com/mens-fashion",
        "keywords": ["لباس مردانه", "پوشاک مردانه", "مد مردانه"],
        "base_score": 82.0,
    },
    {
        "title": "فروشگاه لباس مردانه",
        "platform": "telegram",
        "url": "https://example.com/mens-shop",
        "keywords": ["لباس مردانه", "فروش لباس مردانه", "فروشگاه مردانه"],
        "base_score": 78.0,
    },
    {
        "title": "لباس زنانه مجلسی",
        "platform": "telegram",
        "url": "https://example.com/womenswear",
        "keywords": ["لباس زنانه", "لباس مجلسی", "پوشاک زنانه"],
        "base_score": 80.0,
    },
]


def normalize_text(text: str) -> str:
    text = text.lower().strip()

    replacements = {
        "ي": "ی",
        "ى": "ی",
        "ك": "ک",
    }

    for old, new in replacements.items():
        text = text.replace(old, new)

    return " ".join(text.split())


def calculate_score(query: str, channel: dict) -> float:
    query_normalized = normalize_text(query)
    title_normalized = normalize_text(channel["title"])

    keywords = [
        normalize_text(keyword)
        for keyword in channel["keywords"]
    ]

    score = channel["base_score"]

    if query_normalized == title_normalized:
        return min(score + 18, 100.0)

    if query_normalized in title_normalized:
        return min(score + 10, 100.0)

    if query_normalized in keywords:
        return min(score + 8, 100.0)

    query_words = query_normalized.split()

    matched_words = 0

    for word in query_words:
        if word in title_normalized:
            matched_words += 1
        elif any(word in keyword for keyword in keywords):
            matched_words += 1

    if matched_words == len(query_words) and len(query_words) > 1:
        return min(score + 7, 100.0)

    if matched_words > 0:
        return min(score + 3, 100.0)

    return score


def is_relevant(query: str, channel: dict) -> bool:
    query_normalized = normalize_text(query)
    query_words = query_normalized.split()

    title = normalize_text(channel["title"])

    keywords = [
        normalize_text(keyword)
        for keyword in channel["keywords"]
    ]

    searchable_text = " ".join([title] + keywords)

    if query_normalized in searchable_text:
        return True

    if len(query_words) == 1:
        return query_words[0] in searchable_text

    matched_words = 0

    for word in query_words:
        if word in searchable_text:
            matched_words += 1

    match_ratio = matched_words / len(query_words)

    return match_ratio >= 0.75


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
    query = normalize_text(q)

    results = []

    for channel in CHANNELS:
        if not is_relevant(query, channel):
            continue

        score = calculate_score(query, channel)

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