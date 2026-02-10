# Mailcow HTML Sender

![Python](https://img.shields.io/badge/python-3.11%2B-1f6feb)
![License](https://img.shields.io/badge/license-MIT-2ea043)
![CI](https://img.shields.io/badge/ci-pip--audit-blue)
![Status](https://img.shields.io/badge/status-active-success)

Send HTML emails through Mailcow SMTP with a strict sender allow‑list and optional Mailcow API verification.

## Highlights
- HTML templates loaded from a safe base directory
- Sender allow‑list defined dynamically via `.env`
- Optional Mailcow API check to confirm sender exists
- Strong error handling and clear exit codes

## Architecture
```mermaid
flowchart LR
  User([CLI user]) -->|args| CLI["sender.py / mailcow_sender.cli"]
  CLI --> Config["Config loader"]
  CLI --> API["Mailcow API verify"]
  CLI --> Resolver["HTML path resolver"]
  Resolver --> HTML[(HTML file)]
  CLI --> SMTP["SMTP client"]
  SMTP --> Mailserver[(Mailcow SMTP)]
```

## Data Flow
```mermaid
sequenceDiagram
  participant U as User
  participant C as CLI
  participant CFG as Config
  participant API as Mailcow API
  participant SMTP as SMTP
  participant FS as File System

  U->>C: --from --to --subject --html
  C->>CFG: load config
  CFG-->>C: SMTP + senders
  C->>API: verify sender
  API-->>C: OK / error
  C->>FS: read HTML file
  FS-->>C: HTML content
  C->>SMTP: authenticate + send
  SMTP-->>C: OK
```

## Quick Start
```bash
cd /var/www/mailcow_sender
./install.sh
. .venv/bin/activate
```

## Configuration
Copy `.env.example` to `.env` and fill values.

### Sender configuration
Define allowed senders as JSON:
```
MAILCOW_SENDERS_JSON={"noreply@example.com":{"user":"noreply@example.com","password":"SECRET"}}
```
Or point to a JSON file:
```
MAILCOW_SENDERS_FILE=/path/to/senders.json
```

### Mailcow API verification
```
MAILCOW_API_BASE=https://mail.example.com
MAILCOW_API_KEY=CHANGE_ME
MAILCOW_API_VERIFY=true
```

## Usage
```bash
./sender.py \
  --from noreply@maggi.dev \
  --to someone@example.com \
  --subject "Test" \
  --html folder/template.html
```

`--html` is resolved relative to `HTML_BASE_DIR` and path traversal is blocked.

## Project Structure
- `mailcow_sender/` package code
- `sender.py` CLI entry
- `.env.example` config template
- `install.sh` quick installer
- `.github/workflows/ci.yml` pip‑audit workflow

## Security Notes
- Never commit `.env` or secrets
- Use strong SMTP passwords
- Keep dependencies up to date and run `pip-audit`
