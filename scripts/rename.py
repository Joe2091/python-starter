"""Give the project its own name.

    uv run python scripts/rename.py my-project --description "What it does"

Safe to run again. The Python package stays `app`, so no import changes. Once
you are happy with the name, delete this file and tests/scripts/.
"""

import argparse
import json
import re
import subprocess
from pathlib import Path

PROJECT_ROOT = Path(__file__).parents[1]
VALID_NAME = re.compile(r"[a-z][a-z0-9]*(-[a-z0-9]+)*")


def rename(root: Path, name: str, description: str | None = None) -> None:
    """Rename the project in `root`. If anything is wrong, change nothing."""
    if not VALID_NAME.fullmatch(name):
        raise ValueError(
            f"{name!r} is not a valid name: use lowercase letters, digits and "
            "single dashes, starting with a letter, such as my-project"
        )

    # (file, line to find, what to replace it with)
    edits = [
        ("pyproject.toml", r'^name = ".*"$', f'name = "{name}"'),
        ("README.md", r"\A# .*$", f"# {name}"),
        (
            "src/app/core/settings.py",
            r'^    app_name: str = ".*"$',
            f'    app_name: str = "{name}"',
        ),
    ]
    if description is not None:
        # A JSON string is also a valid TOML string.
        quoted = json.dumps(description, ensure_ascii=False)
        edits.append(
            ("pyproject.toml", r'^description = ".*"$', f"description = {quoted}")
        )

    contents: dict[Path, str] = {}
    for file, pattern, line in edits:
        path = root / file
        text = contents.get(path) or path.read_text(encoding="utf-8")
        # The first match is the right one: [project] opens pyproject.toml.
        found = re.search(pattern, text, flags=re.MULTILINE)
        if found is None:
            raise ValueError(f"Could not find the line to change in {file}")
        contents[path] = text[: found.start()] + line + text[found.end() :]

    for path, text in contents.items():
        path.write_text(text, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Give the project its own name.")
    parser.add_argument("name", help="for example my-project")
    parser.add_argument("--description", help="one sentence about the project")
    arguments = parser.parse_args()

    try:
        rename(PROJECT_ROOT, arguments.name, arguments.description)
    except ValueError as error:
        parser.error(str(error))

    # The lock file records the project's name too.
    subprocess.run(["uv", "lock"], cwd=PROJECT_ROOT, check=True)  # noqa: S607
    print(f"Renamed to {arguments.name}.")


if __name__ == "__main__":
    main()
