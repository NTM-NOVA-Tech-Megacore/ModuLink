"""Project registry, route lookup, inspection, and local function dispatch."""

from __future__ import annotations

import inspect
from typing import Any

from .component import Component, Endpoint
from .errors import (
    AsyncEndpointError,
    ComponentAlreadyRegisteredError,
    ComponentNotFoundError,
    EndpointAlreadyRegisteredError,
    EndpointNotFoundError,
    ProjectConfigurationError,
    RequestValidationError,
)


class Project:
    """Owns the component registry and provides stable local dispatch methods."""

    def __init__(self, name: str, version: str = "0.1.0", description: str = ""):
        if not isinstance(name, str) or not name.strip():
            raise ProjectConfigurationError("Project name must be a non-empty string.")
        if not isinstance(version, str) or not version:
            raise ProjectConfigurationError("Project version must be a non-empty string.")
        self.name = name
        self.version = version
        self.description = description
        self._components: dict[str, Component] = {}
        self._routes: dict[str, Endpoint] = {}

    def add_component(self, component: Component) -> Component:
        if not isinstance(component, Component):
            raise ProjectConfigurationError("add_component() expects a Component instance.")
        if component.name in self._components:
            raise ComponentAlreadyRegisteredError(
                f"Component {component.name!r} is already registered."
            )
        for endpoint_name in component.endpoints:
            route = f"{component.name}/{endpoint_name}"
            if route in self._routes:
                raise EndpointAlreadyRegisteredError(f"Route {route!r} already exists.")
        self._components[component.name] = component
        for endpoint_name, endpoint in component.endpoints.items():
            self._routes[f"{component.name}/{endpoint_name}"] = endpoint
        return component

    @property
    def components(self) -> dict[str, Component]:
        return dict(self._components)

    def _resolve(self, route: str) -> Endpoint:
        if not isinstance(route, str) or route.count("/") != 1:
            raise ProjectConfigurationError(
                "Route must use the format 'component-name/endpoint-name'."
            )
        component_name, endpoint_name = route.split("/", 1)
        if component_name not in self._components:
            raise ComponentNotFoundError(f"Component {component_name!r} is not registered.")
        try:
            return self._routes[route]
        except KeyError as exc:
            raise EndpointNotFoundError(f"Endpoint {route!r} is not registered.") from exc

    @staticmethod
    def _prepare(endpoint: Endpoint, kwargs: dict[str, Any]):
        try:
            bound = endpoint.signature.bind(**kwargs)
        except TypeError as exc:
            raise RequestValidationError(str(exc)) from exc
        for name, value in bound.arguments.items():
            expected = endpoint.signature.parameters[name].annotation
            if expected is inspect.Signature.empty:
                continue
            if expected in (str, int, float, bool):
                valid = type(value) is expected if expected in (bool, int) else isinstance(value, expected)
                if not valid:
                    raise RequestValidationError(
                        f"Input {name!r} must be {expected.__name__}; "
                        f"received {type(value).__name__}."
                    )
        return bound

    def call(self, route: str, **kwargs: Any) -> Any:
        """Invoke a synchronous endpoint. Use acall() for async handlers."""
        endpoint = self._resolve(route)
        if endpoint.is_async:
            raise AsyncEndpointError(
                f"{route!r} is asynchronous; call it with 'await project.acall(...)'."
            )
        bound = self._prepare(endpoint, kwargs)
        return endpoint.handler(*bound.args, **bound.kwargs)

    async def acall(self, route: str, **kwargs: Any) -> Any:
        """Invoke either a synchronous or asynchronous endpoint."""
        endpoint = self._resolve(route)
        bound = self._prepare(endpoint, kwargs)
        result = endpoint.handler(*bound.args, **bound.kwargs)
        if inspect.isawaitable(result):
            return await result
        return result

    def describe(self, route: str | None = None) -> dict[str, Any]:
        """Return metadata for the whole project, one component, or one endpoint."""
        if route is None:
            return {
                "name": self.name,
                "version": self.version,
                "description": self.description,
                "components": {
                    name: self._component_data(component)
                    for name, component in self._components.items()
                },
            }
        if "/" not in route:
            try:
                component = self._components[route]
            except KeyError as exc:
                raise ComponentNotFoundError(f"Component {route!r} is not registered.") from exc
            return self._component_data(component)
        endpoint = self._resolve(route)
        component_name, endpoint_name = route.split("/", 1)
        return {
            "route": route,
            "component_version": self._components[component_name].version,
            "endpoint": self._endpoint_data(endpoint_name, endpoint),
        }

    @staticmethod
    def _endpoint_data(name: str, endpoint: Endpoint) -> dict[str, Any]:
        parameters = []
        for parameter in endpoint.signature.parameters.values():
            parameters.append({
                "name": parameter.name,
                "kind": parameter.kind.name.lower(),
                "required": parameter.default is inspect.Signature.empty,
                "default": None if parameter.default is inspect.Signature.empty else repr(parameter.default),
                "type": (
                    parameter.annotation.__name__
                    if isinstance(parameter.annotation, type)
                    else str(parameter.annotation)
                ) if parameter.annotation is not inspect.Signature.empty else None,
            })
        return {
            "name": name,
            "async": endpoint.is_async,
            "inputs": parameters,
            "return_type": (
                endpoint.signature.return_annotation.__name__
                if isinstance(endpoint.signature.return_annotation, type)
                else str(endpoint.signature.return_annotation)
            ) if endpoint.signature.return_annotation is not inspect.Signature.empty else None,
        }

    @classmethod
    def _component_data(cls, component: Component) -> dict[str, Any]:
        return {
            "name": component.name,
            "version": component.version,
            "description": component.description,
            "endpoints": {
                name: cls._endpoint_data(name, endpoint)
                for name, endpoint in component.endpoints.items()
            },
        }
