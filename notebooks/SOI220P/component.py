# %% [markdown]
# ---
# title: CSForge — SOI220P component port review
# jupyter: python3
# ---
#
# ## Overview
#
# Interactive check that the ports of every SOI220P PDK component are correctly placed.
# Each component is shown in the PhotonForge
# [LiveViewer](https://docs.flexcompute.com/projects/photonforge/en/latest/_autosummary/photonforge.live_viewer.LiveViewer.html),
# one at a time. Answer `y` if its ports are correctly placed, `n` otherwise. At the end,
# the components answered `n` are listed and the LiveViewer is closed.
#
# This script waits for keyboard input, so run it interactively rather than with
# `quarto render`, for example from the repository root:
#
# ```bash
# uv run python notebooks/SOI220P/component.py
# ```
#
# or cell by cell in VS Code.

# %%
# ruff: noqa: D100
import photonforge as pf
from photonforge.live_viewer import LiveViewer

from cornerstone_forge import SOI220P as pdk

tech = pdk.soi220p_pdk()
pf.config.default_technology = tech

# %% [markdown]
# ## 1. Start the LiveViewer
#
# Open the address printed below in a browser to see the components.

# %%
viewer = LiveViewer()

# %% [markdown]
# ## 2. Review the components one by one


# %%
def ask_ports_ok(index: int, total: int, name: str) -> bool:
    """Ask whether the ports of a component are correctly placed, until y or n is entered."""
    while True:
        answer = input(f"[{index}/{total}] {name}: ports correctly placed? [y/n] ")
        if answer.strip().lower() in ("y", "n"):
            return answer.strip().lower() == "y"
        print("Please answer y or n.")


incorrect = []
try:
    for i, name in enumerate(pdk.component_names, start=1):
        component = pdk.component(name, technology=tech)
        viewer(component)
        print(f"{name}: {', '.join(component.ports) or 'no ports'}")
        if not ask_ports_ok(i, len(pdk.component_names), name):
            incorrect.append(name)
finally:
    # Always release the LiveViewer port, even if the review is interrupted.
    viewer.stop()

# %% [markdown]
# ## 3. Summary

# %%
if incorrect:
    print(f"Components with incorrectly placed ports ({len(incorrect)}):")
    for name in incorrect:
        print(f"  - {name}")
else:
    print("All component ports are correctly placed.")
