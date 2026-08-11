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
        "keywords": ["لباس مردانه", "پوشاک مردانه", "پوشاک آقایان", "مد مردانه"],
        "base_score": 85.0,
    },
    {
        "title": "پوشاک مردانه",
        "platform": "rubika",
        "url": "https://example.com/mens-fashion",
        "keywords": ["لباس مردانه", "پوشاک مردانه", "مد مردانه", "آقایان"],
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
        "title": "استایل مردانه و پوشاک آقایان",
        "platform": "telegram",
        "url": "https://example.com/mens-style",
        "keywords": ["استایل مردانه", "پوشاک آقایان", "مد مردانه", "لباس مردانه"],
        "base_score": 76.0,
    },
    {
        "title": "لباس زنانه مجلسی",
        "platform": "telegram",
        "url": "https://example.com/womenswear",
        "keywords": ["لباس زنانه", "لباس مجلسی", "پوشاک زنانه"],
        "base_score": 80.0,
    },
    {
        "title": "مد و استایل زنانه",
        "platform": "rubika",
        "url": "https://example.com/womens-fashion",
        "keywords": ["مد زنانه", "استایل زنانه", "پوشاک زنانه"],
        "base_score": 77.0,
    },
    {
        "title": "کفش و کتانی اسپرت",
        "platform": "telegram",
        "url": "https://example.com/shoes",
        "keywords": ["کفش", "کتانی", "کفش اسپرت", "کتانی مردانه"],
        "base_score": 75.0,
    },
    {
        "title": "کیف و کفش زنانه",
        "platform": "rubika",
        "url": "https://example.com/bags-shoes",
        "keywords": ["کیف", "کفش زنانه", "اکسسوری زنانه"],
        "base_score": 73.0,
    },
    {
        "title": "لوازم آرایشی و زیبایی",
        "platform": "telegram",
        "url": "https://example.com/beauty",
        "keywords": ["آرایشی", "لوازم آرایشی", "زیبایی", "مراقبت پوست"],
        "base_score": 79.0,
    },
    {
        "title": "تکنولوژی و موبایل",
        "platform": "telegram",
        "url": "https://example.com/tech",
        "keywords": ["موبایل", "گوشی", "تکنولوژی", "لوازم دیجیتال"],
        "base_score": 84.0,
    },
    {
        "title": "غذا و آشپزی",
        "platform": "rubika",
        "url": "https://example.com/food",
        "keywords": ["غذا", "آشپزی", "دستور غذا", "آشپزی ایرانی"],
        "base_score": 72.0,
    },
    {
        "title": "دکوراسیون و خانه",
        "platform": "telegram",
        "url": "https://example.com/home",
        "keywords": ["دکوراسیون", "خانه", "دکور منزل", "طراحی داخلی"],
        "base_score": 74.0,
    },
    {
        "title": "ورزش و بدنسازی",
        "platform": "rubika",
        "url": "https://example.com/fitness",
        "keywords": ["ورزش", "بدنسازی", "فیتنس", "تمرین"],
        "base_score": 76.0,
    },
    {
        "title": "سفر و گردشگری ایران",
        "platform": "telegram",
        "url": "https://example.com/travel",
        "keywords": ["سفر", "گردشگری", "ایران", "تور"],
        "base_score": 71.0,
    },
    {
        "title": "اخبار و فناوری",
        "platform": "rubika",
        "url": "https://example.com/news-tech",
        "keywords": ["اخبار", "فناوری", "تکنولوژی", "خبر"],
        "base_score": 70.0,
    },
]


def normalize_text(text: str) -> str:
    text = text.lower().strip()

    replacements = {
        "ي": "ی",
        "ى": "ی",
        "ك": "ک",
        "مردونه": "مردانه",
        "زنونه": "زنانه",
        "آقایون": "آقایان",
        "اقایون": "آقایان",
        "خانوم": "خانم",
        "خانوم‌ها": "خانم ها",
        "خانومها": "خانم ها",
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