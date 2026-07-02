COMMAND_MAP = {
    "whoami":           ("T1033", "System Owner/User Discovery"),
    "id":               ("T1033", "System Owner/User Discovery"),
    "ifconfig":         ("T1016", "Network Configuration Discovery"),
    "ip a":             ("T1016", "Network Configuration Discovery"),
    "ip route":         ("T1016", "Network Configuration Discovery"),
    "netstat":          ("T1049", "System Network Connections Discovery"),
    "ss -":             ("T1049", "System Network Connections Discovery"),
    "ps ":              ("T1057", "Process Discovery"),
    "ps_list":          ("T1057", "Process Discovery"),
    "ls ":              ("T1083", "File and Directory Discovery"),
    "find ":            ("T1083", "File and Directory Discovery"),
    "uname":            ("T1082", "System Information Discovery"),
    "sysinfo":          ("T1082", "System Information Discovery"),
    "cat /etc/passwd":  ("T1003", "OS Credential Dumping"),
    "cat /etc/shadow":  ("T1003", "OS Credential Dumping"),
    "crontab":          ("T1053", "Scheduled Task/Job"),
    "persist_cron":     ("T1053", "Scheduled Task/Job"),
    "persist_bashrc":   ("T1546", "Event Triggered Execution"),
    "persist_systemd":  ("T1543", "Create or Modify System Process"),
    "ssh ":             ("T1021", "Remote Services"),
    "wget":             ("T1105", "Ingress Tool Transfer"),
    "curl":             ("T1105", "Ingress Tool Transfer"),
    "chmod":            ("T1222", "File Permissions Modification"),
    "adaptive":         ("T1001", "Data Obfuscation / Adaptive Beacon"),
    "klog_start":       ("T1056", "Input Capture — documented"),
    "screenshot":       ("T1113", "Screen Capture — documented"),
    "ps_inject":        ("T1055", "Process Injection — documented"),
}

ALL_TECHNIQUES = [
    ("T1033", "User Discovery"),
    ("T1016", "Network Config Discovery"),
    ("T1049", "Network Connections Discovery"),
    ("T1057", "Process Discovery"),
    ("T1083", "File & Dir Discovery"),
    ("T1082", "System Info Discovery"),
    ("T1003", "Credential Dumping"),
    ("T1053", "Scheduled Task"),
    ("T1546", "Event Triggered Execution"),
    ("T1543", "Modify System Process"),
    ("T1021", "Remote Services"),
    ("T1105", "Ingress Tool Transfer"),
    ("T1222", "File Permission Modification"),
    ("T1001", "Data Obfuscation"),
    ("T1573", "Encrypted Channel"),
    ("T1102", "Web Service C2"),
    ("T1056", "Input Capture"),
    ("T1113", "Screen Capture"),
]

def tag_command(command: str) -> tuple:
    cmd = command.strip().lower()
    for keyword, (tid, name) in COMMAND_MAP.items():
        if keyword in cmd:
            return tid, name
    return "T0000", "Unclassified"
