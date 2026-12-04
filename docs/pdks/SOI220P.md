# SOI220P

[PhotonForge](https://docs.flexcompute.com/projects/photonforge/en/latest/) PDK for **Cornerstone's SOI 220 nm passive process with heaters (SOI220P)**, provided by the `cornerstone_forge.SOI220P` subpackage.

Provides a parametric `pf.Technology` definition and a complete component catalogue covering O-band (1310 nm), C-band (1550 nm), and band-agnostic components, backed by Cornerstone GDS cells and YAML port specs.
Process data sourced from [cornerstone-uos/cornerstone-pdk](https://github.com/cornerstone-uos/cornerstone-pdk/tree/main/SOI220P).

The design goal is that **the technology is defined once by the user** and passed explicitly to each component factory — no global state is required.

!!! note "Replaces `si_220nm_passive`"
    SOI220P replaces the former SI 220 nm passive PDK (`cornerstone_forge.si_220nm_passive`, now deprecated). Cornerstone renamed the PDK cells and removed GDS layer 60 (EBL gratings) in this release. See [issue #23](https://github.com/David-GERARD/cornerstone-forge/issues/23).

---

## Quick start

```python
import photonforge as pf
from cornerstone_forge import SOI220P as pdk

# Build the technology once
tech = pdk.soi220p_pdk()

# Instantiate components by name, passing the technology explicitly
wg  = pdk.component("SOI220_1550nm_TE_strip_waveguide", technology=tech)
mmi = pdk.component("SOI220_1550nm_TE_strip_1x2_MMI", technology=tech)
print(list(wg.ports.keys()))   # ['P1', 'P2']
print(list(mmi.ports.keys()))  # ['P1', 'P2', 'P3']

# Or set a global default so technology can be omitted
pf.config.default_technology = tech
wg = pdk.component("SOI220_1550nm_TE_strip_waveguide")
```

---

## Process overview

The SOI220P process uses a standard Silicon-on-Insulator stack. Nominal layer thicknesses:

| Layer | Alias | Thickness (µm) | Material | Notes |
|-------|-------|---------------|----------|-------|
| Buried oxide (BOX) | `box` | 3.00 | SiO₂ | Below Si device layer |
| Strip waveguide | `strip` | 0.22 | Si | Full-etch — 220 nm |
| Rib slab | `rib_slab` | 0.10 | Si | Partial-etch slab |
| DUV gratings | `duv_gratings` | 0.150 | Si | Si left after the 70 nm shallow DUV etch |
| Top oxide (TOX) | `tox` | 2.00 | SiO₂ | Upper cladding |
| Heater filament | `heater_fil` | 0.15 | TiN | Above TOX |
| Contact pad | `contact_pad` | 0.22 | Al | Electrically connected to heater |

---

## Layer map

| Alias | GDS Layer | Description |
|-------|-----------|-------------|
| `grating_duv` | (6, 0) | DUV grating couplers — dark-field, 70 nm etch |
| `wg_lf` | (3, 0) | Waveguide — light-field, 120 nm etch |
| `wg_df` | (4, 0) | Waveguide — dark-field, 120 nm etch |
| `rib_slab` | (5, 0) | Rib slab protect — light-field, 100 nm to BOX |
| `heater_fil` | (39, 0) | TiN heater filaments — light-field |
| `contact_pad` | (41, 0) | Al contact pads — light-field |
| `FloorPlan` | (99, 0) | Cell outline |
| `Label_Etch_DF` | (100, 0) | Labels — dark-field, not DRC-checked |
| `LD_BottomContacts` | (43, 2) | Laser integration — bottom contacts in the laser slot |
| `LD_Trench` | (47, 2) | Laser integration — laser slot |
| `PD_BBox` | (140, 1) | Photodiode bounding box (information only) |
| `LD_BBox` | (143, 1) | Laser die bounding box (information only) |
| `LD_Waveguide` | (144, 1) | Laser waveguide overlay (information only) |
| `PD_Active` | (147, 1) | Photodiode active area (information only) |
| `PD_Exclusion` | (150, 1) | Photodiode exclusion area (information only) |
| `LD_Exclusion` | (151, 1) | Laser die exclusion area (information only) |

`heater_fil` and `contact_pad` are declared electrically shorted in the technology. The laser and photodiode packaging layers have no extrusion.

---

## Port specs

| Name | Waveguide | Band | Core width (µm) | Modes | n_eff target | Default bend radius (µm) |
|------|-----------|------|-----------------|-------|-------------|--------------------------|
| `strip_1310nm` | Strip | O (1310 nm) | 0.40 | 2 — TE + TM | 2.52 | 10 |
| `rib_1310nm_TE` | Rib | O (1310 nm) | 0.40 | 1 — TE only | 2.52 | 25 |
| `strip_1550nm` | Strip | C (1550 nm) | 0.45 | 2 — TE + TM | 2.38 | 10 |
| `rib_1550nm_TE` | Rib | C (1550 nm) | 0.45 | 1 — TE only | 2.38 | 25 |
| `strip_1550nm_MM` | Multimode strip | C (1550 nm) | 10.0 | 1 — TE only | 2.79 | not for bends |
| `rib_1550nm_MM` | Multimode rib | C (1550 nm) | 10.0 | 1 — TE only | 2.79 | not for bends |
| `dc` | — | — | 80.0 | — | — | 0 (electrical) |

The multimode port specs are used at the wide end of the MM2SM tapers. Their simulation widths have not been optimised yet.

---

## Technology API

### `soi220p_pdk`

```python
from cornerstone_forge.SOI220P import soi220p_pdk

tech = soi220p_pdk()                          # process-nominal defaults
tech = soi220p_pdk(waveguide_thickness=0.25)  # override a thickness
tech = soi220p_pdk(include_substrate=True)    # add Si substrate
```

All parameters have process-nominal defaults and can be overridden individually:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `box_thickness` | 3.00 µm | BOX layer thickness |
| `waveguide_thickness` | 0.22 µm | Strip Si thickness |
| `rib_slab_thickness` | 0.10 µm | Rib slab thickness |
| `duv_gratings_thickness` | 0.150 µm | Si thickness left in DUV-etched grating regions |
| `tox_thickness` | 2.00 µm | Top oxide thickness |
| `heater_fil_thickness` | 0.15 µm | TiN heater thickness |
| `contact_pad_thickness` | 0.22 µm | Al contact pad thickness |
| `sidewall_angle_si` | 5.0° | Sidewall angle for all Si extrusions |
| `sidewall_angle_tin` | 5.0° | Sidewall angle for the TiN heater extrusions |
| `sio2` | dispersive SiO₂ | SiO₂ optical/electrical medium |
| `si` | dispersive Si | Silicon optical/electrical medium |
| `tin` | TiN multi-physics | TiN optical + heat + electrical medium |
| `al` | Al (Rakic 1995) | Aluminium medium |
| `air` | ε = 1 | Background medium |
| `include_substrate` | `False` | Append a semi-infinite Si substrate below BOX |

---

## Component catalogue

Ports are named after the YAML port specs: optical ports `o<n>` become `P<n>`, electrical ports `e<n>` become `E<n>`, and fiber ports `vertical_<n>` become `FPvertical_<n>`.

A **Data** model is attached when S-parameter data is available; it is the active model. Optical components without data have a **Tidy3D** model.

### O-band — 1310 nm

| Component | Type | Waveguide | Ports | Port spec | Data |
|-----------|------|-----------|-------|-----------|------|
| `SOI220_1310nm_TE_rib_1x2_MMI` | 1×2 MMI | Rib | P1–P3 | `rib_1310nm_TE` | |
| `SOI220_1310nm_TE_rib_2x2_MMI` | 2×2 MMI | Rib | P1–P4 | `rib_1310nm_TE` | |
| `SOI220_1310nm_TE_rib_90deg_bend` | 90° bend | Rib | P1, P2 | `rib_1310nm_TE` | ✓ |
| `SOI220_1310nm_TE_rib_GC` | Grating coupler | Rib | P1, FPvertical_1 | `rib_1310nm_TE` | |
| `SOI220_1310nm_TE_rib_crossing` | Waveguide crossing | Rib | P1–P4 | `rib_1310nm_TE` | |
| `SOI220_1310nm_TE_rib_waveguide` | Straight waveguide | Rib | P1, P2 | `rib_1310nm_TE` | |
| `SOI220_1310nm_TE_strip_1x2_MMI` | 1×2 MMI | Strip | P1–P3 | `strip_1310nm` | |
| `SOI220_1310nm_TE_strip_1x2_Ysplitter` | 1×2 Y-splitter | Strip | P1–P3 | `strip_1310nm` | |
| `SOI220_1310nm_TE_strip_2x2_MMI` | 2×2 MMI | Strip | P1–P4 | `strip_1310nm` | |
| `SOI220_1310nm_TE_strip_90deg_bend` | 90° bend | Strip | P1, P2 | `strip_1310nm` | ✓ |
| `SOI220_1310nm_TE_strip_GC` | Grating coupler | Strip | P1, FPvertical_1 | `strip_1310nm` | ✓ |
| `SOI220_1310nm_TE_strip_crossing` | Waveguide crossing | Strip | P1–P4 | `strip_1310nm` | ✓ |
| `SOI220_1310nm_TE_strip_waveguide` | Straight waveguide | Strip | P1, P2 | `strip_1310nm` | |

### C-band — 1550 nm

| Component | Type | Waveguide | Ports | Port spec | Data |
|-----------|------|-----------|-------|-----------|------|
| `SOI220_1550nm_TE_rib_1x2_MMI` | 1×2 MMI | Rib | P1–P3 | `rib_1550nm_TE` | |
| `SOI220_1550nm_TE_rib_2x2_MMI` | 2×2 MMI | Rib | P1–P4 | `rib_1550nm_TE` | |
| `SOI220_1550nm_TE_rib_90deg_bend` | 90° bend | Rib | P1, P2 | `rib_1550nm_TE` | ✓ |
| `SOI220_1550nm_TE_rib_GC` | Grating coupler | Rib | P1, FPvertical_1 | `rib_1550nm_TE` | |
| `SOI220_1550nm_TE_rib_MZI` | MZI with heater | Rib | E1, E2, FPvertical_1–3 | `dc` | |
| `SOI220_1550nm_TE_rib_crossing` | Waveguide crossing | Rib | P1–P4 | `rib_1550nm_TE` | |
| `SOI220_1550nm_TE_rib_waveguide` | Straight waveguide | Rib | P1, P2 | `rib_1550nm_TE` | |
| `SOI220_1550nm_TE_rib_MM2SM_taper` | Multimode to single-mode taper | Rib | P1 (MM), P2 | `rib_1550nm_MM`, `rib_1550nm_TE` | |
| `SOI220_1550nm_TE_rib2strip_taper` | Rib to strip converter | Rib, strip | P1 (rib), P2 (strip) | `rib_1550nm_TE`, `strip_1550nm` | |
| `SOI220_1550nm_TE_strip_1x2_MMI` | 1×2 MMI | Strip | P1–P3 | `strip_1550nm` | |
| `SOI220_1550nm_TE_strip_1x2_Ysplitter` | 1×2 Y-splitter | Strip | P1–P3 | `strip_1550nm` | |
| `SOI220_1550nm_TE_strip_2x2_MMI` | 2×2 MMI | Strip | P1–P4 | `strip_1550nm` | |
| `SOI220_1550nm_TE_strip_90deg_bend` | 90° bend | Strip | P1, P2 | `strip_1550nm` | ✓ |
| `SOI220_1550nm_TE_strip_GC` | Grating coupler | Strip | P1, FPvertical_1 | `strip_1550nm` | ✓ |
| `SOI220_1550nm_TE_strip_apodized_GC_focusing_v1p0` | Apodized focusing grating coupler | Strip | P1, FPvertical_1 | `strip_1550nm` | |
| `SOI220_1550nm_TE_strip_MZI` | MZI with heater | Strip | E1, E2, FPvertical_1–3 | `dc` | |
| `SOI220_1550nm_TE_strip_crossing` | Waveguide crossing | Strip | P1–P4 | `strip_1550nm` | ✓ |
| `SOI220_1550nm_TE_strip_waveguide` | Straight waveguide | Strip | P1, P2 | `strip_1550nm` | |
| `SOI220_1550nm_TE_strip_MM2SM_taper` | Multimode to single-mode taper | Strip | P1 (MM), P2 | `strip_1550nm_MM`, `strip_1550nm` | |
| `SOI220_Full_LD_DC1550HP01_Integrated` | Laser integration template, full cell | Strip | P1 | `strip_1550nm` | |
| `SOI220_Full_LD_DC1550HP01_Integrated_or_GC` | Laser integration template, full cell | Strip | P1, FPvertical_1 | `strip_1550nm` | |
| `SOI220_Full_LD_DC1550HP01_Integrated_with_GC` | Laser integration template, full cell | Strip | P1, FPvertical_1 | `strip_1550nm` | |
| `SOI220_Half_LD_DC1550HP01_Integrated` | Laser integration template, half cell | Strip | P1 | `strip_1550nm` | |
| `SOI220_Half_LD_DC1550HP01_Integrated_or_GC` | Laser integration template, half cell | Strip | P1, FPvertical_1 | `strip_1550nm` | |
| `SOI220_Half_LD_DC1550HP01_Integrated_with_GC` | Laser integration template, half cell | Strip | P1, FPvertical_1 | `strip_1550nm` | |
| `SOI220_PD_FCI300B1_Integrated` | Photodiode integration template | Strip | P1 | `strip_1550nm` | |
| `SOI220_PD_FCI300B1_Plain` | Photodiode footprint | — | — | — | |

**Note on MZI ports:** the MZI optical inputs and outputs are routed to on-cell grating couplers, so the MZIs expose fiber ports and the heater's electrical `dc` ports (`E1`, `E2`) only.

### Band-agnostic components

| Component | Type |
|-----------|------|
| `floorplan` | Parametric floorplan |
| `floorplan_5_5mm_x_4_9mm` | Fixed 5.5 × 4.9 mm floorplan |
| `floorplan_11_47mm_x_4_9mm` | Fixed 11.47 × 4.9 mm floorplan |
| `Cell0_SOI220_1550nm_TE_Full_Packaging_Template` | Full-cell packaging template (E1–E62, 28 optical ports from P2 to P31, FPvertical_1–32) |
| `Heater` | TiN heater with two contact pads (E1, E2) |

---

## Package API

### `component(cell_name, technology=None, **kwargs) → pf.Component`

The primary entry point for loading components. Instantiates the named component
using the supplied `technology`, or falls back to `pf.config.default_technology`
if `technology` is `None`. Issues a `RuntimeWarning` when the default technology
name does not match the PDK.

```python
tech = pdk.soi220p_pdk()

# Explicit technology (recommended)
wg = pdk.component("SOI220_1550nm_TE_strip_waveguide", technology=tech)

# Via global default
pf.config.default_technology = tech
wg = pdk.component("SOI220_1550nm_TE_strip_waveguide")
```

### Other names

```python
from cornerstone_forge import SOI220P as pdk

pdk.soi220p_pdk                # parametric technology factory
pdk.components                 # dict[str, Callable] — all component factories
pdk.component_names            # list[str] — all names (oband + cband + allband)
pdk.oband_components           # dict[str, Callable] — O-band factories
pdk.oband_component_names      # list[str] — O-band names
pdk.cband_components           # dict[str, Callable] — C-band factories
pdk.cband_component_names      # list[str] — C-band names
pdk.allband_components         # dict[str, Callable] — band-agnostic factories
pdk.allband_component_names    # list[str] — band-agnostic names
pdk.__version__                # str — technology version
pdk.plot_cross_section()       # Tidy3D cross-section visualisation
```

Each entry in `pdk.components` is a **callable factory** `(tech: pf.Technology, **kwargs) -> pf.Component`.
Use `pdk.component(name, technology=tech)` rather than calling the factories directly.
