"""ASGI entry point: `uvicorn fashion.main:app`."""

from fashion.adapters.api.app import create_app

app = create_app()
