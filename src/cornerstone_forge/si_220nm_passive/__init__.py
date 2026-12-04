"""Deprecated SI 220nm passive PDK, superseded by :mod:`cornerstone_forge.SOI220P`.

Cornerstone replaced its SI 220nm passive PDK with the SOI220P release, which renamed the
PDK cells and removed GDS layer 60. This module no longer provides any PDK content.
"""

import warnings

warnings.warn(
    "cornerstone_forge.si_220nm_passive is deprecated and no longer provides any PDK content: "
    "Cornerstone replaced the SI 220nm passive PDK with SOI220P. "
    "Use cornerstone_forge.SOI220P instead.",
    FutureWarning,
    stacklevel=2,
)
