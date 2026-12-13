"""Terminal inspection commands for a project's project.py declaration file."""

import argparse
import importlib.util
import json
from pathlib import Path
import sys

from .project import Project


def _load_project(path: Path) -> Project:
    if not path.is_file():
        raise FileNotFoundError(f"Project declaration not found: {path}")
    spec = importlib.util.spec_from_file_location("_modulink_user_project", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Could not load project declaration: {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    project = getattr(module, "project", None)
    if not isinstance(project, Project):
        raise TypeError("project.py must expose 'project' as a modulink.Project instance.")
    return project


def main(argv=None):
    parser = argparse.ArgumentParser(prog="modulink", description="Inspect a ModuLink project.")
    parser.add_argument("--project-file", default="project.py", help="Project declaration file.")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("list", help="List the project and all registered components.")
    describe = sub.add_parser("describe", help="Describe a component or endpoint.")
    describe.add_argument("target", help="Component name or component/endpoint route.")
    args = parser.parse_args(argv)

    try:
        project = _load_project(Path(args.project_file))
        data = project.describe() if args.command == "list" else project.describe(args.target)
        print(json.dumps(data, indent=2, ensure_ascii=False))
        return 0
    except Exception as exc:
        print(f"modulink: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
