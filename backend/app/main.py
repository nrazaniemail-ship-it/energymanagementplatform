from fastapi import FastAPI

from app.api import bills
from app.config import get_settings
from app.logging_setup import setup_logging

setup_logging(get_settings().log_level)
app = FastAPI(title="Nemo — Energy Management Platform", version="0.1.0")
app.include_router(bills.router)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}
