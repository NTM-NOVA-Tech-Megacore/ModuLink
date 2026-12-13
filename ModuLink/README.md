# ModuLink

**ModuLink** is a small, local Python framework for defining components and exposing
stable function endpoints between them. It does not start an HTTP server and does
not require ports, sockets, or a network connection.

## Design goals

- Components have explicit names and independently implemented functions.
- Consumers call a stable route such as `knowledge-engine/search`.
- Function signatures describe required and optional inputs.
- The dispatcher validates inputs before invoking a handler.
- Both synchronous and asynchronous handlers are supported.
- A project can inspect its registered components and endpoints.
- The framework stays deliberately small; it does not impose a service container,
  database, network protocol, or plugin-loading policy.

## Quick start

Install in editable mode:

```bash
python -m pip install -e ".[dev]"
```

Create `project.py` in your application root:

```python
from modulink import Component, Project

project = Project(name="ExampleApp", version="0.1.0")

knowledge = Component(name="knowledge-engine", version="1.0.0")

@knowledge.endpoint("search")
def search(query: str, limit: int = 10) -> dict:
    return {"query": query, "limit": limit, "items": []}

project.add_component(knowledge)
```

Call an endpoint from application code:

```python
result = project.call(
    "knowledge-engine/search",
    query="artificial intelligence",
    limit=5,
)
```

For asynchronous handlers:

```python
import asyncio
from modulink import Component, Project

project = Project("AsyncExample")
storage = Component("storage")

@storage.endpoint("read")
async def read(key: str) -> dict:
    return {"key": key, "value": "example"}

project.add_component(storage)

async def main():
    result = await project.acall("storage/read", key="item-1")
    print(result)

asyncio.run(main())
```

`Project.call()` invokes synchronous handlers. If the selected handler is async,
it raises `AsyncEndpointError` and tells the caller to use `Project.acall()`.
`Project.acall()` can invoke either sync or async handlers.

## Inspect the project from the terminal

With `project.py` in the current directory:

```bash
modulink list
modulink describe knowledge-engine
modulink describe knowledge-engine/search
```

Equivalent module invocation:

```bash
python -m modulink list
```

The CLI imports `project.py` and expects it to expose a variable named `project`
containing a `modulink.Project` instance. Importing a project file executes its
top-level Python code; only load project files you trust.

## Contract rules

- Route format: `component-name/endpoint-name`.
- Component and endpoint names are lowercase identifiers containing letters,
  digits, hyphens, or underscores.
- Endpoint arguments are keyword-only at dispatch time.
- Required and optional arguments are discovered from the Python function
  signature.
- Type hints for `str`, `int`, `float`, and `bool` are checked at runtime.
  Other annotations are retained as metadata but are not deeply validated.
- Return values are passed through unchanged.
- Exceptions raised by handlers are not silently swallowed.
- Component and endpoint names must be unique within one project.

## Scope and non-goals for 0.1

ModuLink currently provides registration, inspection, basic input validation,
and local dispatch. It does not yet provide automatic filesystem discovery,
dependency injection, hot reload, remote calls, persistent registries, or
cross-version migration. Those should only be added when a concrete use case
requires them.

## Tests

```bash
python -m pytest
```

## License

MIT. See [LICENSE](LICENSE).
