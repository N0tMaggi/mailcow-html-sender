import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Dict

from dotenv import load_dotenv


@dataclass(frozen=True)
class SenderCredentials:
    user: str
    password: str


@dataclass(frozen=True)
class AppConfig:
    smtp_host: str
    smtp_port: int
    use_starttls: bool
    use_ssl: bool
    timeout: int
    html_base: Path
    api_base: str
    api_key: str
    api_verify: bool
    senders: Dict[str, SenderCredentials]


class ConfigError(ValueError):
    pass


def _parse_bool(value: str, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() == "true"


def _load_senders_from_json(raw: str) -> Dict[str, SenderCredentials]:
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ConfigError("MAILCOW_SENDERS_JSON is not valid JSON.") from exc

    if not isinstance(data, dict) or not data:
        raise ConfigError("MAILCOW_SENDERS_JSON must be a non-empty object.")

    senders: Dict[str, SenderCredentials] = {}
    for sender, creds in data.items():
        if not isinstance(sender, str) or not sender:
            raise ConfigError("Sender keys in MAILCOW_SENDERS_JSON must be strings.")
        if not isinstance(creds, dict):
            raise ConfigError("Sender credentials must be objects.")
        user = str(creds.get("user", "")).strip()
        password = str(creds.get("password", "")).strip()
        if not user or not password:
            raise ConfigError(f"Missing user/password for sender: {sender}")
        senders[sender] = SenderCredentials(user=user, password=password)

    return senders


def _load_senders_from_legacy_env() -> Dict[str, SenderCredentials]:
    senders: Dict[str, SenderCredentials] = {}
    for key, value in os.environ.items():
        if not key.startswith("SMTP_USER_"):
            continue
        suffix = key.replace("SMTP_USER_", "", 1)
        user = value.strip()
        password = os.getenv(f"SMTP_PASS_{suffix}", "").strip()
        sender = user
        if user and password:
            senders[sender] = SenderCredentials(user=user, password=password)
    return senders


def _load_senders() -> Dict[str, SenderCredentials]:
    raw_json = os.getenv("MAILCOW_SENDERS_JSON", "").strip()
    if raw_json:
        return _load_senders_from_json(raw_json)

    json_path = os.getenv("MAILCOW_SENDERS_FILE", "").strip()
    if json_path:
        path = Path(json_path)
        if not path.exists() or not path.is_file():
            raise ConfigError("MAILCOW_SENDERS_FILE does not exist.")
        return _load_senders_from_json(path.read_text(encoding="utf-8"))

    legacy = _load_senders_from_legacy_env()
    if legacy:
        return legacy

    raise ConfigError("No senders configured. Set MAILCOW_SENDERS_JSON or MAILCOW_SENDERS_FILE.")


def load_config() -> AppConfig:
    load_dotenv()

    smtp_host = os.getenv("SMTP_HOST", "").strip()
    smtp_port = int(os.getenv("SMTP_PORT", "0"))
    use_starttls = _parse_bool(os.getenv("SMTP_USE_STARTTLS"), default=False)
    use_ssl = _parse_bool(os.getenv("SMTP_USE_SSL"), default=False)
    timeout = int(os.getenv("SMTP_TIMEOUT", "20"))
    html_base = Path(os.getenv("HTML_BASE_DIR", "/lib/html")).resolve()

    api_base = os.getenv("MAILCOW_API_BASE", "").strip()
    api_key = os.getenv("MAILCOW_API_KEY", "").strip()
    api_verify = _parse_bool(os.getenv("MAILCOW_API_VERIFY"), default=True)

    if not smtp_host or smtp_port <= 0:
        raise ConfigError("SMTP_HOST/SMTP_PORT are missing or invalid.")

    if use_ssl and use_starttls:
        raise ConfigError("Enable only one of SMTP_USE_SSL or SMTP_USE_STARTTLS.")

    senders = _load_senders()

    return AppConfig(
        smtp_host=smtp_host,
        smtp_port=smtp_port,
        use_starttls=use_starttls,
        use_ssl=use_ssl,
        timeout=timeout,
        html_base=html_base,
        api_base=api_base,
        api_key=api_key,
        api_verify=api_verify,
        senders=senders,
    )
