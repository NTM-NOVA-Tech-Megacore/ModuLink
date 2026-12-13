"""Component declarations and endpoint metadata."""

from __future__ import annotations

import inspect
from dataclasses import dataclass
from typing import Any, Callable

from .errors import ProjectConfigurationError
from .naming import validate_name


@dataclass(frozen=True)
class Endpoint:
    """A named callable exposed by a component."""

    name: str
    handler: Callable[..., Any]
    signature: inspect.Signature
    is_async: bool


class Component:
    """Declares a component and the local endpoints it exposes."""

    def __init__(self, name: str, version: str = "0.1.0", description: str = ""):
        self.name = validate_name(name, "component")
        if not version or not isinstance(version, str):
            raise ProjectConfigurationError("Component version must be a non-empty string.")
        self.version = version
        self.description = description
        self._endpoints: dict[str, Endpoint] = {}

    def endpoint(self, name: str):
        """Register a function under this component and return it unchanged."""
        endpoint_name = validate_name(name, "endpoint")

        def decorator(handler: Callable[..., Any]):
            if not callable(handler):
                raise ProjectConfigurationError("An endpoint handler must be callable.")
            if endpoint_name in self._endpoints:
                raise ProjectConfigurationError(
                    f"Endpoint {self.name}/{endpoint_name} is already declared."
                )
            self._endpoints[endpoint_name] = Endpoint(
                name=endpoint_name,
                handler=handler,
                signature=inspect.signature(handler),
                is_async=inspect.iscoroutinefunction(handler),
            )
            return handler

        return decorator

    @property
    def endpoints(self) -> dict[str, Endpoint]:
        """Return a read-only-by-convention snapshot of endpoint metadata."""
        return dict(self._endpoints)
