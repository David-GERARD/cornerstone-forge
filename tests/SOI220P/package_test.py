"""Tests that package-level metadata matches the declared project configuration."""

import importlib
import pathlib
import sys

import pytest

import cornerstone_forge

try:
    import tomllib
except ModuleNotFoundError:
    import tomli as tomllib

# ---------------------------------------------------------------------------
# Version
# ---------------------------------------------------------------------------


def _pyproject_version() -> str:
    """Read the package version from the project's pyproject.toml."""
    pyproject_path = pathlib.Path(__file__).parents[2] / "pyproject.toml"
    with open(pyproject_path, "rb") as f:
        data = tomllib.load(f)
    return data["project"]["version"]


def test_package_version():
    """Test that cornerstone_forge.__version__ matches the version declared in pyproject.toml."""
    assert cornerstone_forge.__version__ == _pyproject_version()


# ---------------------------------------------------------------------------
# Deprecated modules
# ---------------------------------------------------------------------------


def test_si_220nm_passive_is_deprecated():
    """Test that importing the former SI 220nm passive module warns users to use SOI220P."""
    sys.modules.pop("cornerstone_forge.si_220nm_passive", None)
    with pytest.warns(FutureWarning, match=r"Use cornerstone_forge\.SOI220P instead"):
        importlib.import_module("cornerstone_forge.si_220nm_passive")


@pytest.mark.parametrize(
    "technology",
    ["SOI220A", "SOI340", "SOI500", "SiN200", "SiN300", "Si_sus_bias", "Ge_on_Si"],
)
def test_unimplemented_technology_warns(technology):
    """Test that importing a technology that is not implemented yet warns users."""
    module = f"cornerstone_forge.{technology}"
    sys.modules.pop(module, None)
    with pytest.warns(UserWarning, match="not implemented yet"):
        importlib.import_module(module)
