import argparse
import sys
from pathlib import Path

from .api import MailcowApiError, verify_sender
from .config import ConfigError, load_config
from .emailer import MailSendError, send_message


def resolve_html_path(base: Path, html_path: str) -> Path:
    candidate = (base / html_path).resolve()
    if not str(candidate).startswith(str(base)):
        raise ValueError("HTML path is outside HTML_BASE_DIR.")
    if not candidate.exists() or not candidate.is_file():
        raise FileNotFoundError(f"HTML file not found: {candidate}")
    if candidate.suffix.lower() not in {".html", ".htm"}:
        raise ValueError("Only .html or .htm files are allowed.")
    return candidate


def parse_args(choices: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Send HTML email via Mailcow SMTP.")
    parser.add_argument("--from", dest="sender", required=True, choices=sorted(choices))
    parser.add_argument("--to", dest="recipient", required=True)
    parser.add_argument("--subject", dest="subject", required=True)
    parser.add_argument(
        "--html",
        dest="html_path",
        required=True,
        help="Path relative to HTML_BASE_DIR, e.g. folder/template.html",
    )
    return parser.parse_args()


def main() -> int:
    try:
        cfg = load_config()
        args = parse_args(list(cfg.senders.keys()))
        verify_sender(cfg, args.sender)
        html_file = resolve_html_path(cfg.html_base, args.html_path)
        html_body = html_file.read_text(encoding="utf-8")
        send_message(cfg, args.sender, args.recipient, args.subject, html_body)
        print("OK: Email sent.")
        return 0
    except (ConfigError, MailcowApiError, MailSendError, OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
