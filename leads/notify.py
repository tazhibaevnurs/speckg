import logging
from pathlib import Path

import requests
from django.conf import settings

from .models import Lead

logger = logging.getLogger("leads")


def format_lead_message(lead: Lead) -> str:
    extra_lines = ""
    if lead.extra:
        extra_lines = "\n".join(f"{k}: {v}" for k, v in lead.extra.items())
        extra_lines = f"\n\n{extra_lines}"
    return (
        f"Новая заявка SPEC-KG\n"
        f"Тип: {lead.get_form_type_display()}\n"
        f"Имя: {lead.name}\n"
        f"Телефон: {lead.phone}\n"
        f"Telegram: {lead.telegram or '—'}\n"
        f"Источник: {lead.source or '—'}\n"
        f"Страница: {lead.page_url or '—'}\n"
        f"Комментарий: {lead.comment or '—'}"
        f"{extra_lines}"
    )


def _chat_file() -> Path:
    path = Path(settings.MEDIA_ROOT) / ".telegram_chat_id"
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def _api(token: str, method: str, **payload) -> requests.Response:
    return requests.post(
        f"https://api.telegram.org/bot{token}/{method}",
        json=payload,
        timeout=8,
    )


def resolve_chat_id(token: str) -> str:
    """Env chat id, else the private chat that already pressed Start in the bot."""
    configured = (settings.TELEGRAM_CHAT_ID or "").strip()
    if configured:
        return configured
    path = _chat_file()
    if path.is_file():
        saved = path.read_text(encoding="utf-8").strip()
        if saved:
            return saved
    try:
        response = _api(token, "getUpdates", timeout=0, allowed_updates=["message"])
    except requests.RequestException:
        logger.warning("Telegram getUpdates failed while looking for a chat")
        return ""
    if not response.ok:
        logger.warning("Telegram getUpdates HTTP %s", response.status_code)
        return ""
    chat_id = ""
    last_update = 0
    for item in response.json().get("result") or []:
        last_update = max(last_update, int(item.get("update_id") or 0))
        message = item.get("message") or item.get("edited_message") or {}
        chat = message.get("chat") or {}
        if chat.get("type") == "private" and chat.get("id") is not None:
            chat_id = str(chat["id"])
    if last_update:
        try:
            _api(token, "getUpdates", offset=last_update + 1, timeout=0)
        except requests.RequestException:
            logger.warning("Telegram getUpdates offset failed")
    if chat_id:
        path.write_text(chat_id + "\n", encoding="utf-8")
        logger.info("Telegram notifications bound to chat %s", chat_id)
    return chat_id


def notify_telegram(lead: Lead) -> None:
    """Send a saved lead to Telegram. A missing bot setup must not fail the form."""
    text = format_lead_message(lead)[:4000]
    token = (settings.TELEGRAM_BOT_TOKEN or "").strip()
    if not token:
        logger.info("Telegram bot token is empty. Lead #%s saved.", lead.pk)
        return
    chat_id = resolve_chat_id(token)
    if not chat_id:
        logger.info("Telegram chat is not bound yet. Lead #%s saved.", lead.pk)
        return
    try:
        response = _api(token, "sendMessage", chat_id=chat_id, text=text)
    except requests.RequestException:
        logger.warning("Telegram send failed for lead #%s", lead.pk)
        return
    if not response.ok:
        logger.warning("Telegram API %s for lead #%s", response.status_code, lead.pk)
