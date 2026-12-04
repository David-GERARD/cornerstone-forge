"""Tests for CSV-based DataModel loading and integration with PDK components.

These tests verify that:
- :func:`_load_data_model` correctly parses S-parameter CSV files.
- The resulting :class:`pf.DataModel` is registered on each applicable
  component as the ``"Data"`` model and is set as the active model.
- S-matrix data is physically consistent: reciprocity (S_ij = S_ji) holds
  across all frequencies.
"""

import numpy as np
import photonforge as pf
import pytest

from cornerstone_forge import SOI220P as pdk
from cornerstone_forge.SOI220P._utils import _load_data_model

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

_2PORT_NAMES = ["P1", "P2"]
_3PORT_NAMES = ["P1", "P2", "P3"]
_4PORT_NAMES = ["P1", "P2", "P3", "P4"]

_GC_PORT_NAMES = ["P1", "FPvertical_1"]  # CSV order: waveguide port, then fiber port

# Components with an S-parameter CSV, with the component port names in CSV order.
_COMPONENTS_WITH_DATA_MODEL = [
    # O-band
    ("SOI220_1310nm_TE_rib_90deg_bend", _2PORT_NAMES),
    ("SOI220_1310nm_TE_strip_90deg_bend", _2PORT_NAMES),
    ("SOI220_1310nm_TE_strip_GC", _GC_PORT_NAMES),
    ("SOI220_1310nm_TE_strip_crossing", _4PORT_NAMES),
    # C-band
    ("SOI220_1550nm_TE_rib_90deg_bend", _2PORT_NAMES),
    ("SOI220_1550nm_TE_strip_90deg_bend", _2PORT_NAMES),
    ("SOI220_1550nm_TE_strip_GC", _GC_PORT_NAMES),
    ("SOI220_1550nm_TE_strip_crossing", _4PORT_NAMES),
]


@pytest.fixture(scope="module")
def tech() -> pf.Technology:
    """Build the PDK technology once per module and set it as default."""
    t = pdk.soi220p_pdk()
    pf.config.default_technology = t
    return t


# ---------------------------------------------------------------------------
# _load_data_model unit tests
# ---------------------------------------------------------------------------


def test_load_data_model_missing_csv_raises():
    """FileNotFoundError is raised when the CSV does not exist."""
    with pytest.raises(FileNotFoundError, match="S-parameter CSV not found"):
        _load_data_model("nonexistent_component_xyz", _2PORT_NAMES)


@pytest.mark.parametrize("component_name,port_names", _COMPONENTS_WITH_DATA_MODEL)
def test_load_data_model_returns_data_model(component_name, port_names):
    """_load_data_model returns a pf.DataModel instance for every valid CSV."""
    dm = _load_data_model(component_name, port_names)
    assert isinstance(dm, pf.DataModel)


@pytest.mark.parametrize("component_name,port_names", _COMPONENTS_WITH_DATA_MODEL)
def test_data_model_key_count(component_name, port_names):
    """DataModel contains N² S-parameter keys for an N-port component."""
    dm = _load_data_model(component_name, port_names)
    n_ports = len(port_names)
    assert len(dm.keys) == n_ports**2, (
        f"{component_name}: expected {n_ports**2} keys, got {len(dm.keys)}"
    )


@pytest.mark.parametrize("component_name,port_names", _COMPONENTS_WITH_DATA_MODEL)
def test_data_model_port_keys_use_component_names(component_name, port_names):
    """All S-parameter keys reference the supplied component port names."""
    dm = _load_data_model(component_name, port_names)
    expected_port_strs = {f"{p}@0" for p in port_names}
    for in_port, out_port in dm.keys:
        assert in_port in expected_port_strs, (
            f"{component_name}: unexpected in-port key '{in_port}'"
        )
        assert out_port in expected_port_strs, (
            f"{component_name}: unexpected out-port key '{out_port}'"
        )


@pytest.mark.parametrize("component_name,port_names", _COMPONENTS_WITH_DATA_MODEL)
def test_data_model_reciprocity(component_name, port_names):
    """S_ij ≈ S_ji for all port pairs (reciprocity of passive optical device).

    Uses ``atol=2e-2`` to accommodate FDTD numerical noise between independent
    port-excitation runs.
    """
    dm = _load_data_model(component_name, port_names)
    s_arr = dm.s_array  # shape (N_params, N_freqs)
    keys = dm.keys  # (in_port, out_port) -> flat index

    for in_port, out_port in keys:
        s_ij = s_arr[keys[(in_port, out_port)], :]
        s_ji = s_arr[keys[(out_port, in_port)], :]
        assert np.allclose(s_ij, s_ji, atol=2e-2), (
            f"{component_name}: reciprocity violated for "
            f"({in_port!r}, {out_port!r}): max diff = "
            f"{np.max(np.abs(s_ij - s_ji)):.2e}"
        )


# ---------------------------------------------------------------------------
# Component integration tests
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("name", [name for name, _ in _COMPONENTS_WITH_DATA_MODEL])
def test_component_has_data_model(tech, name):
    """Each applicable component exposes a 'Data' model."""
    c = pdk.component(name, technology=tech)
    assert "Data" in c.models, f"{name}: 'Data' model not found in {list(c.models.keys())}"
    assert isinstance(c.models["Data"], pf.DataModel)


@pytest.mark.parametrize("name", [name for name, _ in _COMPONENTS_WITH_DATA_MODEL])
def test_data_model_is_active(tech, name):
    """The 'Data' model is the active model for each applicable component."""
    c = pdk.component(name, technology=tech)
    assert c.active_model.__class__.__name__ == "DataModel", (
        f"{name}: active model is {c.active_model.__class__.__name__!r}, expected 'DataModel'"
    )


@pytest.mark.parametrize("name,port_names", _COMPONENTS_WITH_DATA_MODEL)
def test_data_model_ports_exist_on_component(tech, name, port_names):
    """The ports referenced by the 'Data' model exist on the component."""
    c = pdk.component(name, technology=tech)
    assert set(port_names) <= set(c.ports), f"{name}: {port_names} not all in {list(c.ports)}"
