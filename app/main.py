from fastapi import FastAPI

app = FastAPI(title="AI Customer Support", version="1.0.0")


@app.get("/health")
def health_check() -> dict:
    return {"status": "ok"}
