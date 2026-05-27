from fastapi import FastAPI
from app.config import APP_NAME
from app.database import Base, engine
from app.routers import api_keys, gateway, stats

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=APP_NAME,
    description="A small API gateway that protects upstream API calls with API keys, rate limits, and request logging.",
    version="1.0.0",
)

app.include_router(api_keys.router)
app.include_router(gateway.router)
app.include_router(stats.router)


@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "ok", "service": APP_NAME}
