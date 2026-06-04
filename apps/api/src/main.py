from __future__ import annotations

import logging
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from rppg.logging_config import configure_logging
from rppg.websocket import rppg_socket

DEFAULT_CORS_ORIGINS = ("http://localhost:5173", "http://127.0.0.1:5173")


def get_cors_origins() -> list[str]:
    origins = os.environ.get("PULSE_CV_CORS_ORIGINS")
    if not origins:
        return list(DEFAULT_CORS_ORIGINS)
    return [origin.strip() for origin in origins.split(",") if origin.strip()]


log_file = configure_logging()
logger = logging.getLogger(__name__)
logger.info("pulse-cv api starting log_file=%s", log_file)

app = FastAPI(title="Pulse CV API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=get_cors_origins(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


app.websocket("/ws/rppg")(rppg_socket)
