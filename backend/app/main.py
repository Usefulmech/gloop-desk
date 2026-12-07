from fastapi import FastAPI

app = FastAPI(title="GloopDesk Customer Support API")


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}
