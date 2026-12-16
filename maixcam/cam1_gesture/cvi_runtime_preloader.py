"""Preload CVITEK runtime libs that MaixPy expects before importing maix.

On some MaixCAM images, `/lib/libcviruntime.so` is incomplete for dynamic
relocation while `/usr/bin/lib/libcviruntime.so` exports `CVI_NN_RegisterModel`.
SSH `python3 -c 'import maix'` fails unless these libs are loaded with
RTLD_GLOBAL first. The launcher can hide the issue for some apps; NN apps
(gesture / hand_landmarks / welcomebot) need this preload.
"""

from __future__ import annotations

import ctypes
import os


class CviRuntimePreloader:
    """Load matching CVITEK shared objects into the process before maix."""

    _CANDIDATES: list[str] = [
        "/usr/bin/lib/libcviruntime.so",
        "/usr/bin/lib/libcvikernel.so",
        "/usr/bin/lib/libcnpy.so",
    ]

    def preload(self) -> None:
        """Best-effort RTLD_GLOBAL preload of CVITEK runtime libraries."""
        loaded = 0
        for path in self._CANDIDATES:
            if not os.path.isfile(path):
                print(f"cvi preload skip missing: {path}")
                continue
            try:
                ctypes.CDLL(path, mode=ctypes.RTLD_GLOBAL)
                print(f"cvi preloaded: {path}")
                loaded += 1
            except OSError as error:
                print(f"cvi preload failed {path}: {error}")
        if loaded == 0:
            print(
                "cvi preload: no libs loaded — import maix may fail with "
                "CVI_NN_RegisterModel symbol not found (reflash/update runtime)"
            )
