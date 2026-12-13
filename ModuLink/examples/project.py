"""Example application declaration showing component and endpoint registration."""

from modulink import Component, Project

project = Project(
    name="ExampleApplication",
    version="0.1.0",
    description="A minimal application using ModuLink.",
)

knowledge = Component(
    name="knowledge-engine",
    version="1.0.0",
    description="Stores and searches application knowledge.",
)

@knowledge.endpoint("search")
def search(query: str, limit: int = 10) -> dict:
    """Example endpoint; replace the body with the real search implementation."""
    return {"query": query, "limit": limit, "results": []}

project.add_component(knowledge)
