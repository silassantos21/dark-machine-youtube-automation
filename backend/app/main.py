from fastapi import FastAPI

from app.api.routes import channels, videos

app = FastAPI(title="Dark Machine API", version="0.1.0")
app.include_router(channels.router, prefix="/api/v1")
app.include_router(videos.router, prefix="/api/v1")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
