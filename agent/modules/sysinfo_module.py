import platform, os, subprocess
from agent.modules.base_module import BaseModule

class SysinfoModule(BaseModule):
    name        = "sysinfo"
    description = "Full system recon: OS, user, network, processes"

    def execute(self, args: str = "") -> str:
        lines = [
            f"Hostname : {platform.node()}",
            f"OS       : {platform.system()} {platform.release()}",
            f"Arch     : {platform.machine()}",
            f"User     : {os.getlogin()}",
            f"CWD      : {os.getcwd()}",
            f"PID      : {os.getpid()}",
        ]
        try:
            r = subprocess.run(["ip", "-brief", "addr"],
                               capture_output=True, text=True)
            lines.append(f"\nInterfaces:\n{r.stdout.strip()}")
        except Exception:
            pass
        try:
            r = subprocess.run(["who"], capture_output=True, text=True)
            if r.stdout.strip():
                lines.append(f"\nLogged in:\n{r.stdout.strip()}")
        except Exception:
            pass
        return "\n".join(lines)
