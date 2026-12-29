import os
import re
import subprocess
from typing import Optional


class ADBError(RuntimeError):
    pass


class ADBManager:
    def __init__(self, serial: Optional[str] = None, timeout: int = 20):
        self.serial = serial or os.getenv("ANDROID_SERIAL")
        self.timeout = timeout

    def run(self, *args: str, check: bool = True) -> str:
        command = ["adb"]
        if self.serial:
            command.extend(["-s", self.serial])
        command.extend(args)
        try:
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=self.timeout,
                check=False,
            )
        except (FileNotFoundError, subprocess.TimeoutExpired) as error:
            raise ADBError(str(error)) from error
        if check and result.returncode:
            raise ADBError((result.stderr or "").strip() or (result.stdout or "").strip())
        return (result.stdout or "").strip()

    def shell(self, *args: str, check: bool = True) -> str:
        return self.run("shell", *args, check=check)

    def bluetooth_state(self) -> Optional[bool]:
        setting = self.shell("settings", "get", "global", "bluetooth_on", check=False)
        if setting == "1":
            return True
        if setting == "0":
            return False

        dump = self.shell("dumpsys", "bluetooth_manager", check=False)
        matches = re.findall(r"(?:enabled|mEnabled)\s*[:=]\s*(true|false)", dump, re.I)
        if matches:
            return matches[-1].lower() == "true"
        return None

    def foreground_activity(self) -> str:
        dump = self.shell("dumpsys", "activity", "activities", check=False)
        match = re.search(r"(?:topResumedActivity|mResumedActivity).*?\s([\w.]+/[^\s}]+)", dump)
        return match.group(1) if match else "unknown"

    def package_memory_kb(self, package: str) -> Optional[int]:
        dump = self.shell("dumpsys", "meminfo", package, check=False)
        match = re.search(r"\bTOTAL\s+(\d+)", dump)
        return int(match.group(1)) if match else None

    def package_cpu_snapshot(self, package: str) -> str:
        return self.shell("top", "-b", "-n", "1", check=False)

    def logcat_tail(self, lines: int = 500) -> str:
        return self.run("logcat", "-d", "-t", str(lines), check=False)

    def is_device_bonded(self, device_name: str) -> bool:
        dump = self.shell("dumpsys", "bluetooth_manager", check=False)

        escaped_name = re.escape(device_name)
        bond_section = re.search(r"Bonded devices:(.*?)(?:\n\n|\Z)", dump, re.I | re.S)
        if bond_section:
            section_text = bond_section.group(1)
            if re.search(rf"(?i){escaped_name}", section_text):
                return True

        return bool(re.search(r"bondState=12", dump, re.I))