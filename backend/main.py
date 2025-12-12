"""Entry point for the backend service."""

from __future__ import annotations

import importlib
import logging
import pkgutil
from pathlib import Path
from typing import Iterable

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

logger = logging.getLogger(__name__)

APP_TITLE = "Lo AI Backend"
ROUTERS_PACKAGE = "routers"
ROUTERS_PATH = Path(__file__).parent / ROUTERS_PACKAGE

app = FastAPI(title=APP_TITLE)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _iter_router_modules() -> Iterable[str]:
    """Yield module names present in the routers package."""
    if not ROUTERS_PATH.exists():
        return []
    return (module.name for module in pkgutil.iter_modules([str(ROUTERS_PATH)]))


def include_routers(fastapi_app: FastAPI) -> None:
    """Import routers.* modules and register their `router` objects."""
    for module_name in _iter_router_modules():
        try:
            module = importlib.import_module(f"{ROUTERS_PACKAGE}.{module_name}")
        except ImportError as exc:
            logger.warning("Skipping router module %s: %s", module_name, exc)
            continue

        router = getattr(module, "router", None)
        if router is None:
            logger.debug("Router module %s has no 'router' attribute; skipping", module_name)
            continue

        fastapi_app.include_router(router)


include_routers(app)


@app.get("/api/health", tags=["system"])
async def health_check() -> dict[str, str]:
    """Simple health check endpoint."""
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
