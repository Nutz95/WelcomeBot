"""Optional release of the MaixCam graphical launcher (SSH debug only)."""

import os
import subprocess


class LauncherReleaser:
    """Stop launcher processes only when explicitly requested via env."""

    _PROCESS_NAMES: list[str] = ["launcher", "launcher_daemon"]

    def release_if_requested(self) -> None:
        """Kill launcher when WELCOMEBOT_CAM_STOP_LAUNCHER=1 (never for packaged apps)."""
        flag = os.environ.get("WELCOMEBOT_CAM_STOP_LAUNCHER", "").strip()
        if flag not in {"1", "true", "TRUE", "yes", "YES"}:
            print("launcher left running (set WELCOMEBOT_CAM_STOP_LAUNCHER=1 for SSH debug)")
            return
        for name in self._PROCESS_NAMES:
            completed = subprocess.run(
                ["killall", name],
                check=False,
                capture_output=True,
                text=True,
            )
            if completed.returncode == 0:
                print(f"stopped process: {name}")
            else:
                print(f"launcher release skipped for {name}")
