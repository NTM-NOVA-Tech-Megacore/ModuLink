import asyncio
import pytest

from modulink import (
    AsyncEndpointError,
    Component,
    ComponentAlreadyRegisteredError,
    EndpointNotFoundError,
    Project,
    RequestValidationError,
)


def build_project():
    project = Project("TestProject")
    knowledge = Component("knowledge-engine", version="1.2.0")

    @knowledge.endpoint("search")
    def search(query: str, limit: int = 5):
        return {"query": query, "limit": limit}

    @knowledge.endpoint("async-search")
    async def async_search(query: str):
        return {"query": query, "async": True}

    project.add_component(knowledge)
    return project


def test_sync_dispatch():
    project = build_project()
    assert project.call("knowledge-engine/search", query="AI") == {
        "query": "AI", "limit": 5
    }


def test_optional_argument_override():
    project = build_project()
    assert project.call("knowledge-engine/search", query="AI", limit=2)["limit"] == 2


def test_required_input_validation():
    project = build_project()
    with pytest.raises(RequestValidationError):
        project.call("knowledge-engine/search")


def test_type_validation():
    project = build_project()
    with pytest.raises(RequestValidationError):
        project.call("knowledge-engine/search", query=123)


def test_unknown_endpoint():
    project = build_project()
    with pytest.raises(EndpointNotFoundError):
        project.call("knowledge-engine/missing")


def test_duplicate_component():
    project = build_project()
    with pytest.raises(ComponentAlreadyRegisteredError):
        project.add_component(Component("knowledge-engine"))


def test_sync_call_rejects_async_handler():
    project = build_project()
    with pytest.raises(AsyncEndpointError):
        project.call("knowledge-engine/async-search", query="AI")


def test_async_dispatch():
    project = build_project()
    result = asyncio.run(project.acall("knowledge-engine/async-search", query="AI"))
    assert result == {"query": "AI", "async": True}


def test_async_dispatch_can_call_sync_handler():
    project = build_project()
    result = asyncio.run(project.acall("knowledge-engine/search", query="AI"))
    assert result == {"query": "AI", "limit": 5}


def test_introspection():
    project = build_project()
    data = project.describe("knowledge-engine/search")
    assert data["route"] == "knowledge-engine/search"
    assert data["endpoint"]["inputs"][0]["name"] == "query"
    assert data["endpoint"]["inputs"][0]["required"] is True
    assert data["endpoint"]["inputs"][1]["required"] is False
