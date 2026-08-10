print("hello linkino")
from fastapi import FastAPI

app = FastAPI(title="Linkino API")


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