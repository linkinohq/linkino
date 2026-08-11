from fastapi import FastAPI
from pydantic import BaseModel
from difflib import SequenceMatcher
import re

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
        "keywords": [
            "لباس مردانه",
            "پوشاک مردانه",
            "پوشاک آقایان",
            "مد مردانه",
        ],
        "base_score": 85.0,
    },
    {
        "title": "پوشاک مردانه",
        "platform": "rubika",
        "url": "https://example.com/mens-fashion",
        "keywords": [
            "لباس مردانه",
            "پوشاک مردانه",
            "مد مردانه",
            "آقایان",
        ],
        "base_score": 82.0,
    },
    {
        "title": "فروشگاه لباس مردانه",
        "platform": "telegram",
        "url": "https://example.com/mens-shop",
        "keywords": [
            "لباس مردانه",
            "فروش لباس مردانه",
            "فروشگاه مردانه",
        ],
        "base_score": 78.0,
    },
    {
        "title": "استایل مردانه و پوشاک آقایان",
        "platform": "telegram",
        "url": "https://example.com/mens-style",
        "keywords": [
            "استایل مردانه",
            "پوشاک آقایان",
            "مد مردانه",
            "لباس مردانه",
        ],
        "base_score": 76.0,
    },
    {
        "title": "لباس زنانه مجلسی",
        "platform": "telegram",
        "url": "https://example.com/womenswear",
        "keywords": [
            "لباس زنانه",
            "لباس مجلسی",
            "پوشاک زنانه",
        ],
        "base_score": 80.0,
    },
    {
        "title": "مد و استایل زنانه",
        "platform": "rubika",
        "url": "https://example.com/womens-fashion",
        "keywords": [
            "مد زنانه",
            "استایل زنانه",
            "پوشاک زنانه",
        ],
        "base_score": 77.0,
    },
    {
        "title": "کفش و کتانی اسپرت",
        "platform": "telegram",
        "url": "https://example.com/shoes",
        "keywords": [
            "کفش",
            "کتانی",
            "کفش اسپرت",
            "کتانی مردانه",
        ],
        "base_score": 75.0,
    },
    {
        "title": "کیف و کفش زنانه",
        "platform": "rubika",
        "url": "https://example.com/bags-shoes",
        "keywords": [
            "کیف",
            "کفش زنانه",
            "اکسسوری زنانه",
        ],
        "base_score": 73.0,
    },
    {
        "title": "لوازم آرایشی و زیبایی",
        "platform": "telegram",
        "url": "https://example.com/beauty",
        "keywords": [
            "آرایشی",
            "لوازم آرایشی",
            "زیبایی",
            "مراقبت پوست",
        ],
        "base_score": 79.0,
    },
    {
        "title": "تکنولوژی و موبایل",
        "platform": "telegram",
        "url": "https://example.com/tech",
        "keywords": [
            "موبایل",
            "گوشی",
            "تکنولوژی",
            "لوازم دیجیتال",
        ],
        "base_score": 84.0,
    },
    {
        "title": "غذا و آشپزی",
        "platform": "rubika",
        "url": "https://example.com/food",
        "keywords": [
            "غذا",
            "آشپزی",
            "دستور غذا",
            "آشپزی ایرانی",
        ],
        "base_score": 72.0,
    },
    {
        "title": "دکوراسیون و خانه",
        "platform": "telegram",
        "url": "https://example.com/home",
        "keywords": [
            "دکوراسیون",
            "خانه",
            "دکور منزل",
            "طراحی داخلی",
        ],
        "base_score": 74.0,
    },
    {
        "title": "ورزش و بدنسازی",
        "platform": "rubika",
        "url": "https://example.com/fitness",
        "keywords": [
            "ورزش",
            "بدنسازی",
            "فیتنس",
            "تمرین",
        ],
        "base_score": 76.0,
    },
    {
        "title": "سفر و گردشگری ایران",
        "platform": "telegram",
        "url": "https://example.com/travel",
        "keywords": [
            "سفر",
            "گردشگری",
            "ایران",
            "تور",
        ],
        "base_score": 71.0,
    },
    {
        "title": "اخبار و فناوری",
        "platform": "rubika",
        "url": "https://example.com/news-tech",
        "keywords": [
            "اخبار",
            "فناوری",
            "تکنولوژی",
            "خبر",
        ],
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

    text = re.sub(r"[\u200c\u200d]", " ", text)
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def similarity_score(text1: str, text2: str) -> float:
    return SequenceMatcher(
        None,
        normalize_text(text1),
        normalize_text(text2),
    ).ratio()


def fuzzy_word_match(word: str, candidate: str) -> bool:
    word = normalize_text(word)
    candidate = normalize_text(candidate)

    if not word or not candidate:
        return False

    if word == candidate:
        return True

    if abs(len(word) - len(candidate)) > 1:
        return False

    return similarity_score(word, candidate) >= 0.90


def fuzzy_title_match(query: str, title: str) -> bool:
    query_words = normalize_text(query).split()
    title_words = normalize_text(title).split()

    if not query_words or not title_words:
        return False

    matched_words = 0

    for query_word in query_words:
        if query_word in title_words:
            matched_words += 1
            continue

        if any(
            fuzzy_word_match(query_word, title_word)
            for title_word in title_words
        ):
            matched_words += 1

    return matched_words == len(query_words)


def keyword_phrase_match(query: str, keywords: list[str]) -> bool:
    query_normalized = normalize_text(query)

    for keyword in keywords:
        keyword_normalized = normalize_text(keyword)

        if query_normalized == keyword_normalized:
            return True

        if query_normalized in keyword_normalized:
            return True

    return False


def is_relevant(query: str, channel: dict) -> bool:
    query_normalized = normalize_text(query)

    title = normalize_text(channel["title"])

    keywords = [
        normalize_text(keyword)
        for keyword in channel["keywords"]
    ]

    if query_normalized == title:
        return True

    if query_normalized in title:
        return True

    if fuzzy_title_match(query_normalized, title):
        return True

    if keyword_phrase_match(query_normalized, keywords):
        return True

    return False


def calculate_score(query: str, channel: dict) -> float:
    query_normalized = normalize_text(query)
    title = normalize_text(channel["title"])

    keywords = [
        normalize_text(keyword)
        for keyword in channel["keywords"]
    ]

    score = channel["base_score"]

    if query_normalized == title:
        return min(score + 18, 100.0)

    if query_normalized in title:
        return min(score + 10, 100.0)

    if query_normalized in keywords:
        return min(score + 8, 100.0)

    if fuzzy_title_match(query_normalized, title):
        return min(score + 5, 100.0)

    if keyword_phrase_match(query_normalized, keywords):
        return min(score + 4, 100.0)

    return score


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
    results = []

    for channel in CHANNELS:
        if not is_relevant(q, channel):
            continue

        score = calculate_score(q, channel)

        results.append(
            SearchResult(
                title=channel["title"],
                platform=channel["platform"],
                url=channel["url"],
                score=round(score, 2),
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