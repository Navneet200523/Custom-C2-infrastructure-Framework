"""
Keylogger — Architecture Stub
--------------------------------
MITRE ATT&CK: T1056.001 - Input Capture: Keylogging

CONCEPT:
  Hook into the OS input event system to capture keystrokes silently,
  buffer them, and exfiltrate on the next beacon.

HOW IT WORKS (Linux):
  X11 session:
    - python-xlib XGrabKey / XSelectInput on root window
    - KeyPress events → KeySym → character mapping
  Headless / TTY:
    - Open /dev/input/eventN with evdev
    - Read EV_KEY events (type=1, value=1 = key down)
    - Map keycodes using linux keymap tables
  Storage:
    - Buffer in memory list, flush to /tmp/.<hash> every N keys
    - klog_dump command reads + deletes log, returns via beacon

DETECTION SIGNATURES:
  - Unexpected reads on /dev/input/event* in auditd
  - XGrabKey calls in X11 event logs
  - Hidden temp files in /tmp (dot-prefixed names)

REFERENCES:
  - MITRE ATT&CK T1056 : https://attack.mitre.org/techniques/T1056/
  - python-xlib         : https://github.com/python-xlib/python-xlib
  - evdev docs          : https://python-evdev.readthedocs.io
"""
from agent.modules.base_module import BaseModule

class KeyloggerStub(BaseModule):
    name        = "klog_start"
    description = "Keylogger stub — architecture documented"

    def execute(self, args: str = "") -> str:
        return (
            "[T1056 - Input Capture Stub]\n"
            "Architecture: X11 XGrabKey / evdev → buffer → beacon exfil\n"
            "MITRE: T1056.001 - Keylogging\n"
            "Status: Architecture documented. See keylogger_stub.py"
        )
