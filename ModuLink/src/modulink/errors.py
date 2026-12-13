"""Typed exceptions raised by ModuLink's registration and dispatch layers."""


class ModuLinkError(Exception):
    """Base class for framework errors."""


class ProjectConfigurationError(ModuLinkError):
    """Raised when a project or route declaration is invalid."""


class ComponentAlreadyRegisteredError(ProjectConfigurationError):
    """Raised when a component name is registered more than once."""


class EndpointAlreadyRegisteredError(ProjectConfigurationError):
    """Raised when a route is duplicated within a project."""


class ComponentNotFoundError(ModuLinkError):
    """Raised when a requested component does not exist."""


class EndpointNotFoundError(ModuLinkError):
    """Raised when a requested endpoint does not exist."""


class RequestValidationError(ModuLinkError):
    """Raised when dispatch inputs do not satisfy the handler signature."""


class AsyncEndpointError(ModuLinkError):
    """Raised when call() is used for an asynchronous endpoint."""
