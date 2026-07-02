import importlib

AVAILABLE_MODULES = {
    "sysinfo":  ("agent.modules.sysinfo_module",  "SysinfoModule"),
}

_loaded = {}

def load_module(name: str):
    if name in _loaded:
        return _loaded[name]
    if name not in AVAILABLE_MODULES:
        return None
    path, cls_name = AVAILABLE_MODULES[name]
    try:
        mod          = importlib.import_module(path)
        inst         = getattr(mod, cls_name)()
        _loaded[name] = inst
        return inst
    except Exception as e:
        print(f"[!] Module load failed {name}: {e}")
        return None

def dispatch(command: str):
    """Route command to module. Returns None if not a module command."""
    parts = command.strip().split(" ", 1)
    mod   = load_module(parts[0])
    if mod:
        return mod.execute(parts[1] if len(parts) > 1 else "")
    return None

def list_modules() -> str:
    lines = ["Loaded modules:", "-" * 35]
    for name, (path, _) in AVAILABLE_MODULES.items():
        lines.append(f"  {name:<18} ({path})")
    return "\n".join(lines)
