import smtplib
from email.message import EmailMessage

from .config import AppConfig


class MailSendError(RuntimeError):
    pass


def build_message(sender: str, recipient: str, subject: str, html_body: str) -> EmailMessage:
    msg = EmailMessage()
    msg["From"] = sender
    msg["To"] = recipient
    msg["Subject"] = subject
    msg.set_content("This email contains HTML. Please use an HTML-capable client.")
    msg.add_alternative(html_body, subtype="html")
    return msg


def send_message(cfg: AppConfig, sender: str, recipient: str, subject: str, html_body: str) -> None:
    creds = cfg.senders.get(sender)
    if not creds:
        raise MailSendError("Sender is not configured.")

    msg = build_message(sender, recipient, subject, html_body)

    if cfg.use_ssl:
        server = smtplib.SMTP_SSL(cfg.smtp_host, cfg.smtp_port, timeout=cfg.timeout)
    else:
        server = smtplib.SMTP(cfg.smtp_host, cfg.smtp_port, timeout=cfg.timeout)

    try:
        server.ehlo()
        if cfg.use_starttls:
            server.starttls()
            server.ehlo()
        server.login(creds.user, creds.password)
        server.send_message(msg)
    except smtplib.SMTPException as exc:
        raise MailSendError(f"SMTP error: {exc}") from exc
    finally:
        try:
            server.quit()
        except Exception:
            server.close()
