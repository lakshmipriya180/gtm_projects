"""BaseConnector + the connector registry. To add a new source: subclass BaseConnector,
implement `fetch()`, and add one line to CONNECTOR_REGISTRY — see docs/connectors.md for the
full authoring guide (including ToS/compliance notes per source) before adding one.
"""

from abc import ABC, abstractmethod
from collections.abc import Iterator

from src.core.schemas import ConnectorType, RawItem


class BaseConnector(ABC):
    """One instance per configured `Source` row. `config` is that source's JSONB config."""

    connector_type: ConnectorType

    def __init__(self, source_id: str, config: dict):
        self.source_id = source_id
        self.config = config

    @abstractmethod
    def fetch(self, cursor: str | None = None) -> Iterator[RawItem]:
        """Yield new RawItems since `cursor`. Implementations should be resumable — the
        orchestrator persists whatever cursor value `fetch` sets on `self.next_cursor` after
        each call, via IngestionRun.cursor."""
        raise NotImplementedError

    next_cursor: str | None = None


CONNECTOR_REGISTRY: dict[ConnectorType, type[BaseConnector]] = {}


def register_connector(connector_type: ConnectorType):
    def _wrap(cls: type[BaseConnector]) -> type[BaseConnector]:
        cls.connector_type = connector_type
        CONNECTOR_REGISTRY[connector_type] = cls
        return cls

    return _wrap


def get_connector(connector_type: ConnectorType, source_id: str, config: dict) -> BaseConnector:
    if connector_type not in CONNECTOR_REGISTRY:
        raise ValueError(
            f"No connector registered for {connector_type!r}. "
            f"Registered: {list(CONNECTOR_REGISTRY)}. See docs/connectors.md to add one."
        )
    return CONNECTOR_REGISTRY[connector_type](source_id=source_id, config=config)
