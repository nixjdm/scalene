# Work around this bug: https://github.com/NVIDIA/cuda-python/issues/29
import os

os.environ["LC_ALL"] = "POSIX"

# Jupyter support

from scalene.scalene_magics import *

from scalene.scalene_profiler import (
    profile,
    profile_context,
    profile_decorator,
    profile_run,
    get_last_profile,
)

__all__ = [
    "profile",
    "profile_context",
    "profile_decorator",
    "profile_run",
    "get_last_profile",
]
