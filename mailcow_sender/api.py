import json
import urllib.error
import urllib.request

from .config import AppConfig


class MailcowApiError(RuntimeError):
    pass


def verify_sender(cfg: AppConfig, sender: str) -> None:
    if not cfg.api_verify:
        return
    if not cfg.api_base or not cfg.api_key:
        raise MailcowApiError("MAILCOW_API_BASE or MAILCOW_API_KEY missing.")

    url = cfg.api_base.rstrip("/") + f"/api/v1/get/mailbox/{sender}"
    req = urllib.request.Request(url, headers={"X-API-Key": cfg.api_key})

    try:
        with urllib.request.urlopen(req, timeout=cfg.timeout) as resp:
            body = resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as exc:
        raise MailcowApiError(f"Mailcow API error {exc.code}: {exc.reason}") from exc
    except urllib.error.URLError as exc:
        raise MailcowApiError(f"Mailcow API not reachable: {exc.reason}") from exc

    try:
        payload = json.loads(body)
    except json.JSONDecodeError as exc:
        raise MailcowApiError("Mailcow API response is not JSON.") from exc

    if payload in (None, {}, [], ""):
        raise MailcowApiError("Mailcow API: sender does not exist.")
