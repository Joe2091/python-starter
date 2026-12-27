import shutil
import tomllib
from pathlib import Path
from typing import Any

import pytest

from scripts.rename import rename

PROJECT_ROOT = Path(__file__).parents[2]
EDITED_FILES = ["pyproject.toml", "README.md", "src/app/core/settings.py"]


@pytest.fixture
def project(tmp_path: Path) -> Path:
    """A copy of the files that renaming touches."""
    for file in EDITED_FILES:
        (tmp_path / file).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(PROJECT_ROOT / file, tmp_path / file)
    return tmp_path


def read_metadata(project: Path) -> dict[str, Any]:
    metadata: dict[str, Any] = tomllib.loads(
        (project / "pyproject.toml").read_text(encoding="utf-8")
    )["project"]
    return metadata


def test_name_changes_everywhere(project: Path) -> None:
    rename(project, "my-shop")

    settings = (project / "src/app/core/settings.py").read_text(encoding="utf-8")
    readme = (project / "README.md").read_text(encoding="utf-8")
    assert read_metadata(project)["name"] == "my-shop"
    assert 'app_name: str = "my-shop"' in settings
    assert readme.startswith("# my-shop\n")


def test_description_is_kept_unless_given(project: Path) -> None:
    before = read_metadata(project)["description"]

    rename(project, "my-shop")

    assert read_metadata(project)["description"] == before


def test_description_can_contain_any_text(project: Path) -> None:
    description = 'Sells "fine" lamps \\1 💡'

    rename(project, "my-shop", description)

    assert read_metadata(project)["description"] == description


def test_renaming_again_works(project: Path) -> None:
    rename(project, "app")
    rename(project, "my-shop")

    metadata = tomllib.loads((project / "pyproject.toml").read_text(encoding="utf-8"))
    assert metadata["project"]["name"] == "my-shop"
    assert metadata["tool"]["uv"]["build-backend"]["module-name"] == "app"


@pytest.mark.parametrize(
    "name", ["My Project", "my_shop", "2shop", "-shop", "shop\n", ""]
)
def test_invalid_names_change_nothing(project: Path, name: str) -> None:
    before = [(project / file).read_bytes() for file in EDITED_FILES]

    with pytest.raises(ValueError, match="lowercase"):
        rename(project, name)

    assert [(project / file).read_bytes() for file in EDITED_FILES] == before


def test_unrecognised_file_changes_nothing(project: Path) -> None:
    (project / "README.md").write_text("No title here\n", encoding="utf-8")
    before = (project / "pyproject.toml").read_bytes()

    with pytest.raises(ValueError, match=r"README\.md"):
        rename(project, "my-shop")

    assert (project / "pyproject.toml").read_bytes() == before
