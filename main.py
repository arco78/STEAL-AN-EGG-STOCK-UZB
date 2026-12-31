# -*- coding: utf-8 -*-
"""Ishga tushirish: python main.py  (bot.py o'zgarmaydi, yonida tursin)."""
from __future__ import annotations

import asyncio
import json
import os
from typing import Any

import aiohttp
from aiohttp import web
from aiogram import Bot
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, Message

import bot as app_bot

db, log = app_bot.db, app_bot.log

REQUIRED_BOTS = {
    "musiqatashabot": os.getenv("BOT1_TOKEN", "").strip(),
    "arco_ai_javob_bot": os.getenv("BOT2_TOKEN", "").strip(),
}


async def bots_started(user_id: int) -> bool:
    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=8)) as s:
        for name, token in REQUIRED_BOTS.items():
            if not token:
                log.warning("@%s tokeni yo‘q, tekshirilmadi", name)
                continue
            try:
                url = f"https://api.telegram.org/bot{token}/sendChatAction"
                async with s.post(url, json={"chat_id": user_id, "action": "typing"}) as r:
                    if r.status in (400, 403):  # start bosmagan yoki bloklagan
                        return False
                    if r.status != 200:
                        log.warning("@%s tekshiruvi: HTTP %s", name, r.status)
            except Exception as exc:  # noqa: BLE001
                log.warning("@%s tekshiruvi: %s", name, type(exc).__name__)
    return True


_old_is_subscribed, _old_gate_kb, _old_gate_text = app_bot.is_subscribed, app_bot.gate_kb, app_bot.gate_text


async def is_subscribed(bot: Bot, user_id: int) -> bool:
    return await bots_started(user_id) and await _old_is_subscribed(bot, user_id)


def gate_kb(channels: list[dict[str, Any]]) -> InlineKeyboardMarkup:
    rows = [
        [InlineKeyboardButton(text=f"🤖 | @{n} ga /start", url=f"https://t.me/{n}?start=1")]
        for n in REQUIRED_BOTS
    ]
    return InlineKeyboardMarkup(inline_keyboard=rows + _old_gate_kb(channels).inline_keyboard)


def gate_text(channels: list[dict[str, Any]], again: bool = False) -> str:
    return _old_gate_text(channels, again) + "\n\n🤖 | Pastdagi ikkala botga ham /start bosing."


async def send_gate(message: Message, again: bool = False) -> None:
    channels = db.list_channels(only_active=True)
    await message.answer(gate_text(channels, again), reply_markup=gate_kb(channels))


app_bot.is_subscribed = is_subscribed
app_bot.gate_kb = gate_kb
app_bot.gate_text = gate_text
app_bot.send_gate = send_gate


# Username yozib admin panelga kirishni yopish
@web.middleware
async def no_username_login(request: web.Request, handler):
    if request.method == "POST" and request.path.rstrip("/") == "/api/auth/owner":
        try:
            body = await request.json()
            body.pop("username", None)
        except Exception:  # noqa: BLE001
            body = {}
        request._read_bytes = json.dumps(body).encode("utf-8")
    return await handler(request)


_old_build_web_app = app_bot.build_web_app


def build_web_app() -> web.Application:
    app = _old_build_web_app()
    app.middlewares.append(no_username_login)
    return app


app_bot.build_web_app = build_web_app


if __name__ == "__main__":
    asyncio.run(app_bot.main())
