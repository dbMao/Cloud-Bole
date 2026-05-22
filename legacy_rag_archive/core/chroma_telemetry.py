from __future__ import annotations

from typing import Any

from chromadb.config import Settings, System
from chromadb.telemetry.product import ProductTelemetryClient, ProductTelemetryEvent
from overrides import override


NO_OP_CHROMA_TELEMETRY = "RAG.core.chroma_telemetry.NoOpProductTelemetryClient"


class NoOpProductTelemetryClient(ProductTelemetryClient):
    """Disable Chroma product telemetry without relying on PostHog internals."""

    def __init__(self, system: System) -> None:
        super().__init__(system)

    @override
    def capture(self, event: ProductTelemetryEvent) -> None:
        return None


def build_chroma_settings(**overrides: Any) -> Settings:
    return Settings(
        anonymized_telemetry=False,
        chroma_product_telemetry_impl=NO_OP_CHROMA_TELEMETRY,
        chroma_telemetry_impl=NO_OP_CHROMA_TELEMETRY,
        **overrides,
    )

