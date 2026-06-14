"""
FastAPI application entry point.
Initializes the app, CORS middleware, and LM Studio client lifecycle.
"""

import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import CORS_ORIGINS
from routes import chat
from services.lmstudio_client import LMStudioClient

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    datefmt="%H:%M:%S",
)
logger: logging.Logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """
    App lifespan handler — manages startup and shutdown of shared resources.
    Creates the LMStudioClient on startup and closes it on shutdown.
    """
    # Startup
    logger.info("🚀 Starting ChatBot backend...")
    client = LMStudioClient()
    chat.lm_client = client
    logger.info("✅ LM Studio client initialized")
    logger.info("📡 LM Studio endpoint: http://localhost:1234/v1/chat/completions")

    yield  # App is running

    # Shutdown
    logger.info("🛑 Shutting down ChatBot backend...")
    await client.close()
    logger.info("✅ LM Studio client closed")


# Create the FastAPI app
app: FastAPI = FastAPI(
    title="ChatBot AI Assistant",
    description="A full-stack AI assistant powered by LM Studio",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS middleware — allow the frontend to communicate with the backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(chat.router)


@app.get("/")
async def root() -> dict[str, str]:
    """Health check endpoint."""
    return {
        "status": "online",
        "message": "ChatBot AI Assistant backend is running.",
    }
