<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/Flask-3.x-000000?style=for-the-badge&logo=flask&logoColor=white" />
  <img src="https://img.shields.io/badge/License-Educational-red?style=for-the-badge" />
  <img src="https://img.shields.io/badge/MITRE%20ATT%26CK-Integrated-FF6600?style=for-the-badge" />
</p>

# 🔴 RedOps — Custom C2 Infrastructure Framework

> A modular, extensible Command-and-Control (C2) framework built from scratch for **red team operations**, **penetration testing education**, and **adversary simulation research**.

---

## ⚠️ Legal Disclaimer

> **This tool is provided strictly for authorized security testing, academic research, and educational purposes only.**
>
> Unauthorized use of this framework against systems you do not own or have explicit written permission to test is **illegal** and **unethical**. The authors assume **no liability** for misuse. Always obtain proper authorization before conducting any security assessments.

---

## 📖 Overview

**RedOps** is a custom-built Command-and-Control infrastructure framework designed to simulate real-world adversary behavior in controlled environments. It provides red teamers and security researchers with a fully functional C2 pipeline — from implant deployment to operator tasking to automated MITRE ATT&CK-mapped reporting.

### Why RedOps?

- **Built for learning** — Understand how real C2 frameworks operate under the hood
- **MITRE ATT&CK native** — Every command is automatically mapped to ATT&CK techniques
- **Multi-channel comms** — HTTP, HTTPS (TLS), and DNS tunneling
- **Modular architecture** — Plugin system for easy capability extension
- **Full operator experience** — Rich CLI + real-time web dashboard
- **Automated reporting** — Generate PDF pentest reports with technique heatmaps

---

## 🏗️ Architecture

```
┌──────────────────────────────────────────────────────────────────┐
│                        OPERATOR LAYER                           │
│  ┌─────────────────┐           ┌──────────────────────────┐     │
│  │   Rich CLI       │           │   Web Dashboard (Flask)  │     │
│  │   c2_cli.py      │           │   Real-time SocketIO     │     │
│  └────────┬─────────┘           └────────────┬─────────────┘     │
│           │            REST API               │                  │
│           └──────────────┬────────────────────┘                  │
├──────────────────────────┼───────────────────────────────────────┤
│                     C2 SERVER                                    │
│  ┌───────────────────────┼───────────────────────────────┐      │
│  │              ┌────────▼────────┐                       │      │
│  │              │  Flask Router   │                       │      │
│  │              └────────┬────────┘                       │      │
│  │    ┌──────────┬───────┼───────┬──────────┐            │      │
│  │    ▼          ▼       ▼       ▼          ▼            │      │
│  │ HTTP(S)    DNS     Crypto   SQLite   MITRE Mapper     │      │
│  │ Listener  Listener Engine   Models   Auto-Tagger      │      │
│  └───────────────────────────────────────────────────────┘      │
├──────────────────────────────────────────────────────────────────┤
│                      AGENT (IMPLANT)                             │
│  ┌───────────────────────────────────────────────────────┐      │
│  │  Beacon Loop ──▶ Execute Tasks ──▶ Return Results     │      │
│  │                                                       │      │
│  │  Modules: Sysinfo │ Persistence │ Adaptive Beacon     │      │
│  │  Stubs:   Keylogger │ Process Injection               │      │
│  └───────────────────────────────────────────────────────┘      │
└──────────────────────────────────────────────────────────────────┘
```

---

## ✨ Features

### Core Infrastructure
| Feature | Description |
|---|---|
| **HTTP Listener** | RESTful Flask C2 server with beacon/task/result endpoints |
| **HTTPS Listener** | TLS-encrypted C2 with self-signed certificate support |
| **DNS Listener** | Covert DNS tunneling for firewall evasion |
| **AES-256 Encryption** | CBC-mode payload encryption with random IV per message |
| **SQLite Database** | Persistent storage for agents, tasks, and results |

### Agent Capabilities
| Module | Description | MITRE Technique |
|---|---|---|
| **System Recon** | OS, hostname, username, network info | T1082, T1033 |
| **Command Execution** | Arbitrary shell command execution | T1059 |
| **Persistence** | Cron job / systemd service installation | T1053 |
| **Adaptive Beaconing** | ML-based (IsolationForest) smart beacon timing | T1029 |
| **Keylogger** *(stub)* | Keystroke capture interface | T1056 |
| **Process Injection** *(stub)* | Memory injection interface | T1055 |

### Operator Tools
| Tool | Description |
|---|---|
| **Rich CLI** | Full-featured terminal UI with colored tables and MITRE tagging |
| **Web Dashboard** | Real-time Flask + SocketIO dashboard with live agent status |
| **PDF Report Generator** | Automated pentest report with MITRE ATT&CK technique heatmap |

### Security & Evasion
- 🔐 AES-256-CBC encrypted payloads
- 🕐 Jittered beacon intervals to evade timing analysis
- 🤖 AI-powered adaptive beaconing (IsolationForest ML model)
- 📦 PyInstaller binary compilation (no Python needed on target)
- 🌐 Multi-channel comms (HTTP / HTTPS / DNS)

---

## 📂 Project Structure

```
RedOps-C2/
├── agent/                          # Implant (runs on target)
│   ├── agent.py                    # Main HTTP beacon agent
│   ├── dns_agent.py                # DNS tunneling agent
│   ├── modules/                    # Post-exploitation modules
│   │   ├── base_module.py          # Abstract plugin interface
│   │   ├── sysinfo_module.py       # System reconnaissance
│   │   ├── persistence.py          # Cron/systemd persistence
│   │   ├── adaptive_beacon.py      # ML-based beacon timing
│   │   ├── plugin_loader.py        # Dynamic module loader
│   │   ├── keylogger_stub.py       # Keylogger (interface only)
│   │   └── process_injection_stub.py # Injection (interface only)
│   ├── evasion/                    # AV evasion techniques
│   └── comms/                      # Communication channels
│
├── server/                         # C2 Server
│   ├── listeners/
│   │   ├── http_listener.py        # HTTP C2 listener (Flask)
│   │   ├── https_listener.py       # HTTPS/TLS C2 listener
│   │   └── dns_listener.py         # DNS tunneling listener
│   ├── crypto/
│   │   └── encryption.py           # AES-256-CBC crypto engine
│   └── db/
│       └── models.py               # SQLAlchemy ORM models
│
├── operator/                       # Operator interface
│   ├── cli/
│   │   └── c2_cli.py               # Rich CLI operator console
│   └── dashboard/
│       ├── app.py                  # Flask web dashboard
│       ├── templates/              # Jinja2 HTML templates
│       └── static/                 # CSS/JS assets
│
├── shared/                         # Shared utilities
│   ├── config.py                   # Global configuration
│   ├── secure_config.py            # Env-based secret management
│   └── mitre_mapper.py             # ATT&CK technique auto-tagger
│
├── reports/                        # Report generation
│   ├── generate_report.py          # PDF report engine
│   ├── templates/                  # Report HTML templates
│   └── output/                     # Generated report PDFs
│
├── certs/                          # TLS certificates
│   ├── cert.pem                    # Self-signed certificate
│   └── key.pem                     # Private key
│
├── tests/                          # Test suite
├── docs/                           # Documentation
├── requirements.txt                # Python dependencies
└── README.md                       # This file
```

---

## 🚀 Installation

### Prerequisites

- **Python 3.10+**
- **pip** and **venv**
- **OpenSSL** (for TLS certificate generation)
- **Linux** recommended (Ubuntu/Kali)

### Setup

```bash
# 1. Clone the repository
git clone https://github.com/Navneet200523/Custom-C2-infrastructure-Framework.git
cd Custom-C2-infrastructure-Framework

# 2. Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate        # Linux/macOS
# venv\Scripts\activate         # Windows

# 3. Install dependencies
pip install --upgrade pip
pip install -r requirements.txt

# 4. (Optional) Generate TLS certificates for HTTPS
mkdir -p certs && cd certs
openssl req -x509 -newkey rsa:4096 \
  -keyout key.pem -out cert.pem \
  -days 365 -nodes \
  -subj "/C=US/ST=State/L=City/O=RedOps/CN=redops.local"
cd ..
```

---

## 🎮 Usage

### 1. Start the C2 Server

```bash
# HTTP mode (default)
python server/listeners/http_listener.py

# HTTPS mode (TLS encrypted)
python server/listeners/https_listener.py

# DNS tunneling mode
python server/listeners/dns_listener.py
```

### 2. Deploy the Agent (on target machine)

```bash
# Run directly
python agent/agent.py

# Or compile to standalone binary (no Python required on target)
pyinstaller --onefile --noconsole agent/agent.py --name redops_agent
# Binary output: dist/redops_agent
```

> **⚙️ Configure** the `C2_URL` variable in `agent/agent.py` to point to your C2 server IP before deployment.

### 3. Operate via CLI

```bash
# List connected agents
python operator/cli/c2_cli.py agents

# Queue a command (auto-tagged with MITRE technique)
python operator/cli/c2_cli.py task <AGENT_ID> "whoami"
python operator/cli/c2_cli.py task <AGENT_ID> "cat /etc/passwd"
python operator/cli/c2_cli.py task <AGENT_ID> "netstat -tulpn"

# View task results
python operator/cli/c2_cli.py results <AGENT_ID>
```

### 4. Web Dashboard

```bash
python operator/dashboard/app.py
# Navigate to http://localhost:5001 in your browser
```

### 5. Generate Report

```bash
python reports/generate_report.py
# PDF output saved to reports/output/
```

---

## 🗺️ MITRE ATT&CK Mapping

RedOps automatically maps operator commands to [MITRE ATT&CK](https://attack.mitre.org/) techniques:

| Command | Technique ID | Technique Name |
|---|---|---|
| `whoami` | T1033 | System Owner/User Discovery |
| `ifconfig` / `ip a` | T1016 | System Network Configuration Discovery |
| `netstat` | T1049 | System Network Connections Discovery |
| `ps` | T1057 | Process Discovery |
| `ls` / `find` | T1083 | File and Directory Discovery |
| `cat /etc/passwd` | T1003 | OS Credential Dumping |
| `crontab` | T1053 | Scheduled Task/Job |
| `wget` / `curl` | T1105 | Ingress Tool Transfer |
| `chmod` | T1222 | File and Directory Permissions Modification |
| `ssh` | T1021 | Remote Services |
| `scp` | T1041 | Exfiltration Over C2 Channel |

---

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default |
|---|---|---|
| `C2_HOST` | Server bind address | `0.0.0.0` |
| `C2_PORT` | Server port | `5000` |
| `AES_KEY` | Encryption key (hex) | Auto-generated |
| `BEACON_INTERVAL` | Agent check-in interval (seconds) | `30` |
| `BEACON_JITTER` | ± random jitter (seconds) | `10` |

### Configuration Files

- [config.py](file:///d:/NIRMA/PROJECTS/c2%20infra/shared/config.py) — Global settings (host, port, DB path, beacon timing)
- [secure_config.py](file:///d:/NIRMA/PROJECTS/c2%20infra/shared/secure_config.py) — Environment-based secret management

---

## 🧪 Testing

```bash
# Run test suite
pytest tests/ -v

# Verify server starts
python server/listeners/http_listener.py &
curl http://localhost:5000/agents
```

---

## 🗓️ Development Roadmap

- [x] **Phase 1** — Core C2 infrastructure (HTTP listener, agent, CLI, encryption)
- [x] **Phase 2** — Web dashboard, DNS tunneling, persistence, PDF reporting
- [x] **Phase 3** — HTTPS/TLS, AI adaptive beaconing, plugin architecture
- [ ] **Phase 4** — ICMP tunneling, lateral movement modules, multi-operator support
- [ ] **Phase 5** — Malleable C2 profiles, traffic shaping, cloud redirectors

---

## 🛠️ Tech Stack

| Component | Technology |
|---|---|
| **Language** | Python 3.10+ |
| **Server** | Flask, Flask-SocketIO, Flask-SQLAlchemy |
| **Database** | SQLite (SQLAlchemy ORM) |
| **Encryption** | PyCryptodome (AES-256-CBC) |
| **CLI** | Click, Rich |
| **Dashboard** | Flask + SocketIO + Jinja2 |
| **Reporting** | WeasyPrint (HTML→PDF) |
| **ML** | Scikit-learn (IsolationForest) |
| **MITRE** | mitreattack-python |
| **Binary Build** | PyInstaller |

---

## 🤝 Contributing

Contributions are welcome for **educational and defensive security purposes**. Please:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/new-module`)
3. Commit your changes (`git commit -m 'Add new module'`)
4. Push to the branch (`git push origin feature/new-module`)
5. Open a Pull Request

---

## 📜 License

This project is for **educational and authorized security testing purposes only**. See the [Legal Disclaimer](#️-legal-disclaimer) above.

---

## 📬 Contact

**Navneet** — [GitHub Profile](https://github.com/Navneet200523)

---

<p align="center">
  <b>Built for learning. Built for defense. Use responsibly.</b>
</p>
