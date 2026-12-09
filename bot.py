# -*- coding: utf-8 -*-
"""
Stok kuzatuvchi Telegram bot (aiogram 3.x) — faqat o'zbek tilida.
Saqlash: SQLite (stdlib). Stok manbai: simulyatsiya yoki API (STOCK_SOURCE).
"""
import asyncio
import html
import json
import logging
import math
import os
import random
import re
import sqlite3
import sys
import time
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional

import subprocess

try:  # requirements.txt kerak bo'lmasligi uchun: aiogram bo'lmasa o'zi o'rnatadi
    import aiogram  # noqa: F401
except ImportError:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", "aiogram>=3.13,<4"])

from aiogram import Bot, Dispatcher, F, Router
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.exceptions import TelegramBadRequest, TelegramForbiddenError
from aiogram.filters import Command, CommandStart
from aiogram.methods import EditMessageText, SendMessage, SendPhoto
from aiogram.types import (
    BotCommand,
    CallbackQuery,
    FSInputFile,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    Message,
    ReplyKeyboardMarkup,
)

# ───────────────────────── SOZLAMALAR ─────────────────────────


def load_env(path: str = ".env") -> None:
    p = Path(path)
    if not p.exists():
        return
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


load_env()

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
GAME_NAME = os.getenv("GAME_NAME", "Steal an Egg")

# Majburiy obuna: bot ikkala joyda ham ADMIN bo'lishi kerak
CHANNEL_ID = os.getenv("CHANNEL_ID", "@arco_muzzz")
CHANNEL_URL = os.getenv("CHANNEL_URL", "https://t.me/arco_muzzz")
CHANNEL_TITLE = os.getenv("CHANNEL_TITLE", "Steal an Egg • Kanal")
CHAT_ID = os.getenv("CHAT_ID", "@stealegguzbchat")
CHAT_URL = os.getenv("CHAT_URL", "https://t.me/stealegguzbchat")
CHAT_TITLE = os.getenv("CHAT_TITLE", "Steal an Egg • Chat")

BANNER_PATH = os.getenv("BANNER_PATH", "banner.jpg")  # bo'lmasa — oddiy matn
BANNER_URL = os.getenv("BANNER_URL", "")

STOCK_SOURCE = os.getenv("STOCK_SOURCE", "sim")  # sim | api
STOCK_API_URL = os.getenv("STOCK_API_URL", "")
STOCK_API_KEY = os.getenv("STOCK_API_KEY", "")
SIM_INTERVAL = int(os.getenv("SIM_INTERVAL", "300"))  # sim: stok necha sekundda almashadi
POLL_SECONDS = int(os.getenv("POLL_SECONDS", "20"))
DB_PATH = os.getenv("DB_PATH", "bot.db")

# Premium (custom) emojilar: {"🥚": "5368324170671202286", ...}
OWNER_ID = int(os.getenv("OWNER_ID", "6546431946") or 6546431946)  # emoji ID larni saqlay oladigan egasi
EMOJI_FILE = os.getenv("EMOJI_FILE", "emojis.json")
# Render'da fayl o'chib ketmasligi uchun ID larni shu yerga ham yozib qo'yishingiz mumkin:
PREMIUM_EMOJIS: dict = {
    # "🥚": "5368324170671202286",
}

TZ = timezone(timedelta(hours=5))  # O'zbekiston vaqti

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
log = logging.getLogger("stockbot")

# ───────────────────────── MA'LUMOTLAR (KATALOG) ─────────────────────────
# O'yindagi haqiqiy ro'yxatga moslab o'zgartiring.
RARITIES = ["COMMON", "RARE", "EPIC", "LEGENDARY", "MYTHIC", "SECRET"]
RARITY_WEIGHT = {"COMMON": 40, "RARE": 25, "EPIC": 15, "LEGENDARY": 10, "MYTHIC": 6, "SECRET": 4}

CATALOG = [
    {"name": "Basic Chick", "world": "Farm", "rarity": "COMMON", "income": "$5K/s", "speed": "1K"},
    {"name": "Meadow Fox", "world": "Farm", "rarity": "RARE", "income": "$80K/s", "speed": "5K"},
    {"name": "Sand Scarab", "world": "Desert", "rarity": "COMMON", "income": "$12K/s", "speed": "2K"},
    {"name": "Dune Sphinx", "world": "Desert", "rarity": "EPIC", "income": "$3M/s", "speed": "40K"},
    {"name": "Coral Turtle", "world": "Ocean", "rarity": "RARE", "income": "$150K/s", "speed": "8K"},
    {"name": "Abyss Leviathan", "world": "Ocean", "rarity": "LEGENDARY", "income": "$90M/s", "speed": "2M"},
    {"name": "Magma Drake", "world": "Volcano", "rarity": "EPIC", "income": "$5M/s", "speed": "60K"},
    {"name": "Inferno Phoenix", "world": "Volcano", "rarity": "MYTHIC", "income": "$600M/s", "speed": "20M"},
    {"name": "Star Jellyfish", "world": "Aliens", "rarity": "LEGENDARY", "income": "$120M/s", "speed": "5M"},
    {"name": "Nebula Wolf", "world": "Aliens", "rarity": "MYTHIC", "income": "$800M/s", "speed": "40M"},
    {"name": "Aurora Stag", "world": "Aliens", "rarity": "SECRET", "income": "$1.2B/s", "speed": "150B"},
    {"name": "Void Serpent", "world": "Aliens", "rarity": "SECRET", "income": "$2.5B/s", "speed": "300B"},
]
EGG_NAMES = [c["name"] for c in CATALOG]
WORLDS = sorted({c["world"] for c in CATALOG})

# ───────────────────────── MATNLAR (O'ZBEKCHA) ─────────────────────────
BTN_STOCK = "📊 | Stokni ko‘rish"
BTN_HISTORY = "🕒 | Stok tarixi"
BTN_AUTO = "🔔 | Avto-stoklar"
BTN_BIOMES = "🌐 | Biomlar"
BTN_SETTINGS = "⚙️ | Bot sozlamalari"

E = html.escape


def main_menu() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=BTN_STOCK), KeyboardButton(text=BTN_HISTORY)],
            [KeyboardButton(text=BTN_AUTO), KeyboardButton(text=BTN_BIOMES)],
            [KeyboardButton(text=BTN_SETTINGS)],
        ],
        resize_keyboard=True,
    )


def welcome_text() -> str:
    return (
        "<b>Bot nimalarga qodir?</b>\n\n"
        f"👋 | Salom, men {E(GAME_NAME)} stoklarini kuzatib boraman 🥚\n\n"
        "⚙️ | Filtrlarni o‘zingizga moslang va stokda sizga kerakli obyekt/tuxum "
        "paydo bo‘lganda bildirishnoma oling!"
    )


def gate_text(again: bool = False) -> str:
    if again:
        return (
            "🛡️ | <b>OBUNA TALAB ETILADI</b>\n\n"
            "Botning barcha funksiyalaridan foydalanish uchun kanallarga obuna bo‘ling:\n"
            f"1. {E(CHANNEL_TITLE)}\n2. {E(CHAT_TITLE)}\n\n"
            "Yuqoridagi kanallarga obuna bo‘ling va «Obunani tekshirish» tugmasini bosing 👇"
        )
    return (
        "🛡️ | <b>OBUNA TALAB ETILADI</b>\n\n"
        "<blockquote>ℹ️ | Botdan to‘liq foydalanish uchun quyidagi kanallarga obuna bo‘ling "
        "va «Obunani tekshirish» tugmasini bosing:</blockquote>"
    )


def gate_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=f"📢 | {CHANNEL_TITLE}", url=CHANNEL_URL)],
            [InlineKeyboardButton(text=f"👥 | {CHAT_TITLE}", url=CHAT_URL)],
            [InlineKeyboardButton(text="✅ | Obunani tekshirish", callback_data="chk_sub")],
        ]
    )


def menu_text(user) -> str:
    uname = f"@{user.username}" if user.username else user.full_name
    return (
        f"Salom <b>{E(uname)}</b> ({user.id}), eng zo‘r stok botiga xush kelibsiz — "
        f"{E(GAME_NAME)} 🥚\n\n"
        "🎛️ | <b>Tugmalar bo‘yicha navigatsiya:</b>\n"
        "<blockquote>"
        "📊 | <b>Stokni ko‘rish</b> — O‘yindagi joriy stokni ko‘rsatadi.\n\n"
        "🔔 | <b>Avto-stoklar</b> — Avto-stok funksiyasini yoqadi / o‘chiradi.\n\n"
        "🕒 | <b>Stok tarixi</b> — Oxirgi paydo bo‘lishlar tarixini ko‘rsatadi.\n\n"
        "🌐 | <b>Biomlar</b> — Biomlar bo‘yicha oxirgi paydo bo‘lishlar tarixini ko‘rsatadi.\n\n"
        "⚙️ | <b>Bot sozlamalari</b> — Kerakli obyekt/tuxumlar, noyoblik, biomlar va tilni "
        "tanlash sozlamalarini ochadi."
        "</blockquote>\n"
        "Bot bilan ishlash uchun pastdagi navigatsiya tugmalaridan foydalaning 👇"
    )


# ───────────────────────── STOK MODELI VA MANBA ─────────────────────────
@dataclass
class Stock:
    stock_id: str
    name: str
    world: str
    rarity: str
    income: str
    speed: str
    appeared_at: int
    expires_at: int


def simulate_stock() -> Stock:
    """Test uchun: har SIM_INTERVAL soniyada deterministik yangi stok."""
    slot = int(time.time() // SIM_INTERVAL)
    rnd = random.Random(slot)
    item = rnd.choices(CATALOG, weights=[RARITY_WEIGHT[c["rarity"]] for c in CATALOG])[0]
    start = slot * SIM_INTERVAL
    return Stock(str(slot), item["name"], item["world"], item["rarity"],
                 item["income"], item["speed"], start, start + SIM_INTERVAL)


async def fetch_api_stock() -> Stock:
    """
    >>> HAQIQIY MANBA ULASH JOYI <<<
    API/parser javobini Stock ga aylantiring. Quyidagi maydon nomlarini
    o'zingizdagi JSON ga moslang.
    """
    import aiohttp  # aiogram bilan birga o'rnatiladi

    headers = {"Authorization": f"Bearer {STOCK_API_KEY}"} if STOCK_API_KEY else {}
    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=10)) as s:
        async with s.get(STOCK_API_URL, headers=headers) as r:
            r.raise_for_status()
            d = await r.json()
    appeared = int(d.get("appeared_at", time.time()))
    return Stock(
        stock_id=str(d.get("id", f"{d['name']}:{appeared}")),
        name=d["name"],
        world=d.get("world", "Noma’lum"),
        rarity=str(d.get("rarity", "COMMON")).upper(),
        income=str(d.get("income", "—")),
        speed=str(d.get("speed", "—")),
        appeared_at=appeared,
        expires_at=int(d.get("expires_at", appeared + 300)),
    )


async def get_stock() -> Optional[Stock]:
    try:
        if STOCK_SOURCE == "api" and STOCK_API_URL:
            return await fetch_api_stock()
        return simulate_stock()
    except Exception as exc:  # noqa: BLE001
        log.warning("Stok olishda xato: %s", exc)
        return None


# ───────────────────────── BAZA ─────────────────────────
class DB:
    KINDS = {"eggs", "rarities", "biomes"}

    def __init__(self, path: str):
        self.c = sqlite3.connect(path, check_same_thread=False)
        self.c.row_factory = sqlite3.Row
        self.c.executescript(
            """
            CREATE TABLE IF NOT EXISTS users(
                user_id INTEGER PRIMARY KEY, name TEXT,
                auto INTEGER DEFAULT 0,
                eggs TEXT DEFAULT '[]', rarities TEXT DEFAULT '[]', biomes TEXT DEFAULT '[]');
            CREATE TABLE IF NOT EXISTS history(
                id INTEGER PRIMARY KEY AUTOINCREMENT, stock_id TEXT UNIQUE,
                name TEXT, world TEXT, rarity TEXT, income TEXT, speed TEXT, appeared_at INTEGER);
            """
        )
        self.c.commit()

    def upsert_user(self, uid: int, name: str) -> None:
        self.c.execute(
            "INSERT INTO users(user_id, name) VALUES(?, ?) "
            "ON CONFLICT(user_id) DO UPDATE SET name=excluded.name",
            (uid, name),
        )
        self.c.commit()

    def get_user(self, uid: int) -> dict:
        row = self.c.execute("SELECT * FROM users WHERE user_id=?", (uid,)).fetchone()
        if not row:
            self.upsert_user(uid, "")
            row = self.c.execute("SELECT * FROM users WHERE user_id=?", (uid,)).fetchone()
        return {
            "user_id": row["user_id"],
            "auto": bool(row["auto"]),
            "eggs": json.loads(row["eggs"]),
            "rarities": json.loads(row["rarities"]),
            "biomes": json.loads(row["biomes"]),
        }

    def set_auto(self, uid: int, value: bool) -> None:
        self.c.execute("UPDATE users SET auto=? WHERE user_id=?", (int(value), uid))
        self.c.commit()

    def set_filter(self, uid: int, kind: str, values: list) -> None:
        if kind not in self.KINDS:
            raise ValueError(kind)
        self.c.execute(f"UPDATE users SET {kind}=? WHERE user_id=?",
                       (json.dumps(values, ensure_ascii=False), uid))
        self.c.commit()

    def clear_filters(self, uid: int) -> None:
        self.c.execute("UPDATE users SET eggs='[]', rarities='[]', biomes='[]' WHERE user_id=?", (uid,))
        self.c.commit()

    def add_history(self, st: Stock) -> bool:
        cur = self.c.execute(
            "INSERT OR IGNORE INTO history(stock_id,name,world,rarity,income,speed,appeared_at) "
            "VALUES(?,?,?,?,?,?,?)",
            (st.stock_id, st.name, st.world, st.rarity, st.income, st.speed, st.appeared_at),
        )
        self.c.commit()
        return cur.rowcount > 0

    def last_history(self, limit: int = 10, world: Optional[str] = None) -> list:
        if world:
            q, a = "SELECT * FROM history WHERE world=? ORDER BY id DESC LIMIT ?", (world, limit)
        else:
            q, a = "SELECT * FROM history ORDER BY id DESC LIMIT ?", (limit,)
        return self.c.execute(q, a).fetchall()

    def last_with_rarity(self, rarities: list, limit: int = 1) -> list:
        if not rarities:
            return []
        marks = ",".join("?" * len(rarities))
        return self.c.execute(
            f"SELECT * FROM history WHERE rarity IN ({marks}) ORDER BY id DESC LIMIT ?",
            (*rarities, limit),
        ).fetchall()

    def auto_users(self) -> list:
        rows = self.c.execute("SELECT user_id FROM users WHERE auto=1").fetchall()
        return [self.get_user(r["user_id"]) for r in rows]


db = DB(DB_PATH)

# ───────────────────────── YORDAMCHILAR ─────────────────────────


def now_str() -> str:
    return datetime.now(TZ).strftime("%H:%M:%S")


def ts_str(ts: int) -> str:
    return datetime.fromtimestamp(ts, TZ).strftime("%H:%M:%S")


def ago_str(ts: int) -> str:
    diff = max(0, int(time.time()) - int(ts))
    if diff < 60:
        return "hozirgina"
    if diff < 3600:
        return f"{diff // 60} daq oldin"
    if diff < 86400:
        return f"{diff // 3600} soat oldin"
    return f"{diff // 86400} kun oldin"


def stock_card(st: Stock, title: str = "📊 | <b>O‘YINDAGI JORIY STOK:</b>") -> str:
    left = math.ceil((st.expires_at - time.time()) / 60)
    left_txt = f"{left} daq" if left > 0 else "tugagan"
    return (
        f"{title}\n\n<blockquote>"
        f"🥚 | Paydo bo‘ldi: {E(st.name)}\n"
        f"🌐 | Dunyo: {E(st.world)}\n"
        f"✨ | Noyoblik: {E(st.rarity)}\n"
        f"⏱️ | Xaritada: {left_txt}\n"
        f"💰 | Daromad: ~{E(st.income)}\n"
        f"👟 | Tavsiya etilgan tezlik: {E(st.speed)}"
        f"</blockquote>\n"
        f"🕒 | Yangilangan: {now_str()}"
    )


def stock_kb(group: bool = False) -> InlineKeyboardMarkup:
    rows = [[InlineKeyboardButton(text="🔄 Yangilash", callback_data="refresh")]]
    if not group:  # guruh/chatda sozlamalar tugmasi chiqmaydi
        rows.append([InlineKeyboardButton(text="⚙️ Bot sozlamalari", callback_data="set:main")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def parse_chat_id(v: str):
    try:
        return int(v)
    except ValueError:
        return v


async def is_subscribed(bot: Bot, user_id: int) -> bool:
    for chat in (CHANNEL_ID, CHAT_ID):
        try:
            m = await bot.get_chat_member(parse_chat_id(chat), user_id)
        except Exception as exc:  # noqa: BLE001
            # Tekshirib bo'lmasa (bot admin emas / kanal topilmadi) — foydalanuvchini to'smaymiz
            log.warning("getChatMember(%s) xato: %s -> bu joy tekshirilmadi (bot admin ekanini tekshiring)", chat, exc)
            continue
        if m.status in ("left", "kicked"):
            return False
        if m.status == "restricted" and not getattr(m, "is_member", True):
            return False
    return True


async def safe_edit(cb: CallbackQuery, text: str, kb: Optional[InlineKeyboardMarkup] = None) -> bool:
    try:
        await cb.message.edit_text(text, reply_markup=kb)
        return True
    except TelegramBadRequest as exc:
        if "message is not modified" in str(exc):
            return False
        raise


def matches(user: dict, st: Stock) -> bool:
    def ok(sel: list, v: str) -> bool:
        return not sel or v in sel

    return ok(user["eggs"], st.name) and ok(user["rarities"], st.rarity) and ok(user["biomes"], st.world)


# ───────────────────── GURUH /stock: FAQAT YUQORI NOYOBLIK ─────────────────────
MIN_RARITY_GROUP = os.getenv("MIN_RARITY_GROUP", "SECRET").upper()  # shu daraja va undan yuqori


def rarity_ok(r: str) -> bool:
    r = str(r).upper()
    if r in RARITIES and MIN_RARITY_GROUP in RARITIES:
        return RARITIES.index(r) >= RARITIES.index(MIN_RARITY_GROUP)
    return r == MIN_RARITY_GROUP


def group_text(st: Stock) -> str:
    """Guruhda faqat SECRET (va undan yuqori) stokni ko'rsatadi; bo'lmasa — oxirgisini."""
    if rarity_ok(st.rarity):
        return stock_card(st)
    allowed = [x for x in RARITIES if rarity_ok(x)] or [MIN_RARITY_GROUP]
    rows = db.last_with_rarity(allowed, 1)
    head = "📊 | <b>O‘YINDAGI JORIY STOK:</b>\n\n"
    if not rows:
        return (head + f"ℹ️ | Hozir <b>{E(MIN_RARITY_GROUP)}</b> stok yo‘q.\n"
                "Hali birorta ham qayd etilmagan.\n\n"
                f"🕒 | Yangilangan: {now_str()}")
    r = rows[0]
    return (
        head + f"ℹ️ | Hozir <b>{E(MIN_RARITY_GROUP)}</b> stok yo‘q. Oxirgisi:\n\n<blockquote>"
        f"🥚 | Paydo bo‘ldi: {E(r['name'])}\n"
        f"🌐 | Dunyo: {E(r['world'])}\n"
        f"✨ | Noyoblik: {E(r['rarity'])}\n"
        f"💰 | Daromad: ~{E(r['income'])}\n"
        f"👟 | Tavsiya etilgan tezlik: {E(r['speed'])}\n"
        f"🕒 | Paydo bo‘lgan: {ts_str(r['appeared_at'])} ({ago_str(r['appeared_at'])})"
        f"</blockquote>\n"
        f"🕒 | Yangilangan: {now_str()}"
    )


# ───────────────────────── PREMIUM EMOJILAR ─────────────────────────
VS16 = "️"
_emoji_map: dict = {}
_emoji_re: Optional[re.Pattern] = None


def load_emojis() -> None:
    """emojis.json dan {oddiy_emoji: custom_emoji_id} xaritasini yuklaydi."""
    global _emoji_map, _emoji_re
    data: dict = dict(PREMIUM_EMOJIS)
    p = Path(EMOJI_FILE)
    if p.exists():
        try:
            data.update(json.loads(p.read_text(encoding="utf-8")))
        except (OSError, ValueError) as exc:
            log.warning("%s o‘qilmadi: %s", EMOJI_FILE, exc)
    variants: dict = {}
    for k, v in data.items():
        base = k.replace(VS16, "")
        if base and str(v).isdigit():
            variants[base] = str(v)
            variants[base + VS16] = str(v)
    _emoji_map = variants
    if variants:
        keys = sorted(variants, key=len, reverse=True)
        _emoji_re = re.compile("|".join(re.escape(k) for k in keys))
    else:
        _emoji_re = None
    log.info("Premium emoji soni: %d", len(variants) // 2)


def px(text: str) -> str:
    """Matndagi oddiy emojilarni <tg-emoji> bilan almashtiradi (xaritada bo'lsa)."""
    if not text or not _emoji_re:
        return text
    return _emoji_re.sub(
        lambda m: f'<tg-emoji emoji-id="{_emoji_map[m.group(0)]}">{m.group(0)}</tg-emoji>', text
    )


class PremiumBot(Bot):
    """Chiquvchi matn/caption lardagi emojilarni avtomatik premium emojiga aylantiradi."""

    async def __call__(self, method, request_timeout=None):
        if isinstance(method, (SendMessage, EditMessageText)) and method.text:
            method.text = px(method.text)
        elif isinstance(method, SendPhoto) and isinstance(method.caption, str):
            method.caption = px(method.caption)
        return await super().__call__(method, request_timeout)


# ───────────────────────── HANDLERLAR ─────────────────────────
router = Router()


def _has_custom_emoji(m: Message) -> bool:
    return bool(m.from_user and m.from_user.id == OWNER_ID and m.entities
                and any(e.type == "custom_emoji" for e in m.entities))


@router.message(_has_custom_emoji)
async def owner_emoji_capture(message: Message) -> None:
    """Egasi premium emoji yuborsa — ID sini emojis.json ga saqlaydi."""
    p = Path(EMOJI_FILE)
    try:
        data = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    except (OSError, ValueError):
        data = {}
    lines = []
    for e in message.entities:
        if e.type != "custom_emoji":
            continue
        char = e.extract_from(message.text).replace(VS16, "")
        data[char] = e.custom_emoji_id
        lines.append(f"{char} → <code>{e.custom_emoji_id}</code>")
    p.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    load_emojis()
    await message.answer("✅ Saqlandi:\n" + "\n".join(lines))


async def send_gate(message: Message, again: bool = False) -> None:
    await message.answer(gate_text(again), reply_markup=gate_kb())


async def send_menu(message: Message, user) -> None:
    await message.answer(menu_text(user), reply_markup=main_menu())


async def guard(message: Message) -> bool:
    db.upsert_user(message.from_user.id, message.from_user.full_name)
    if await is_subscribed(message.bot, message.from_user.id):
        return True
    await send_gate(message, again=True)
    return False


@router.message(CommandStart())
async def cmd_start(message: Message) -> None:
    u = message.from_user
    db.upsert_user(u.id, u.full_name)
    try:
        if BANNER_PATH and Path(BANNER_PATH).exists():
            await message.answer_photo(FSInputFile(BANNER_PATH), caption=welcome_text())
        elif BANNER_URL:
            await message.answer_photo(BANNER_URL, caption=welcome_text())
        else:
            await message.answer(welcome_text())
    except TelegramBadRequest as exc:
        log.warning("Banner yuborilmadi: %s", exc)
        await message.answer(welcome_text())

    if await is_subscribed(message.bot, u.id):
        await send_menu(message, u)
    else:
        await send_gate(message)


@router.callback_query(F.data == "chk_sub")
async def cb_check_sub(cb: CallbackQuery) -> None:
    if await is_subscribed(cb.bot, cb.from_user.id):
        await cb.answer("✅ Obuna tasdiqlandi!")
        try:
            await cb.message.delete()
        except TelegramBadRequest:
            pass
        await send_menu(cb.message, cb.from_user)
    else:
        await cb.answer("❌ Siz hali barcha kanallarga obuna bo‘lmagansiz!", show_alert=True)
        try:
            await safe_edit(cb, gate_text(again=True), gate_kb())
        except TelegramBadRequest:
            pass


# ── Stokni ko'rish ──
@router.message(F.text == BTN_STOCK)
async def btn_stock(message: Message) -> None:
    if not await guard(message):
        return
    st = await get_stock()
    if not st:
        await message.answer("⚠️ | Stok ma’lumotini olib bo‘lmadi. Birozdan so‘ng qayta urinib ko‘ring.")
        return
    db.add_history(st)
    await message.answer(stock_card(st), reply_markup=stock_kb())


@router.message(Command("stock"))
@router.message(F.text.func(lambda t: t.strip().lower() in ("stock", "stok")))
async def cmd_stock(message: Message) -> None:
    """/stock yoki oddiy 'stock' / 'stok' — chatda (guruhda ham) joriy stokni chiqaradi."""
    is_private = message.chat.type == "private"
    if is_private and not await guard(message):
        return
    st = await get_stock()
    if not st:
        await message.reply("⚠️ | Stok ma’lumotini olib bo‘lmadi. Birozdan so‘ng qayta urinib ko‘ring.")
        return
    db.add_history(st)
    text = stock_card(st) if is_private else group_text(st)
    await message.reply(text, reply_markup=stock_kb(group=not is_private))


@router.callback_query(F.data == "refresh")
async def cb_refresh(cb: CallbackQuery) -> None:
    st = await get_stock()
    if not st:
        await cb.answer("⚠️ Stok olinmadi, keyinroq urinib ko‘ring.", show_alert=True)
        return
    db.add_history(st)
    in_group = cb.message.chat.type != "private"
    text = group_text(st) if in_group else stock_card(st)
    if await safe_edit(cb, text, stock_kb(group=in_group)):
        await cb.answer("🔄 Yangilandi!")
    else:
        await cb.answer("Stok o‘zgarmagan.")


# ── Avto-stoklar ──
@router.message(F.text == BTN_AUTO)
async def btn_auto(message: Message) -> None:
    if not await guard(message):
        return
    uid = message.from_user.id
    user = db.get_user(uid)
    new_state = not user["auto"]
    db.set_auto(uid, new_state)
    if new_state:
        await message.answer(
            "🔔 | <b>Stok yangilanishi haqidagi avtomatik bildirishnomalar yoqildi!</b>\n\n"
            "<blockquote>ℹ️ | «⚙️ | Bot sozlamalari» bo‘limida siz tanlagan obyekt/tuxumlar "
            "stokda paydo bo‘lganda bot sizga avtomatik xabar yuboradi.</blockquote>\n"
            "🕒 | <b>Avto-stok funksiyasi cheklovsiz ishlaydi</b> — uni o‘zingiz "
            "o‘chirmaguningizcha davom etadi."
        )
    else:
        await message.answer(
            "🔕 | <b>Stok yangilanishi haqidagi avtomatik bildirishnomalar o‘chirildi.</b>\n\n"
            "Qayta yoqish uchun «🔔 | Avto-stoklar» tugmasini bosing."
        )


# ── Stok tarixi ──
def history_text() -> str:
    rows = db.last_history(10)
    if not rows:
        return "🕒 | <b>STOK TARIXI</b>\n\nHozircha tarix bo‘sh."
    lines = [
        f"🥚 {E(r['name'])} — ✨ {E(r['rarity'])}\n🌐 {E(r['world'])} · 🕒 {ts_str(r['appeared_at'])} ({ago_str(r['appeared_at'])})"
        for r in rows
    ]
    return "🕒 | <b>STOK TARIXI (oxirgi 10 ta):</b>\n\n<blockquote>" + "\n\n".join(lines) + "</blockquote>"


def history_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="🔄 Yangilash", callback_data="hist_refresh")]]
    )


@router.message(F.text == BTN_HISTORY)
async def btn_history(message: Message) -> None:
    if not await guard(message):
        return
    st = await get_stock()
    if st:
        db.add_history(st)
    await message.answer(history_text(), reply_markup=history_kb())


@router.callback_query(F.data == "hist_refresh")
async def cb_hist_refresh(cb: CallbackQuery) -> None:
    st = await get_stock()
    if st:
        db.add_history(st)
    if await safe_edit(cb, history_text(), history_kb()):
        await cb.answer("🔄 Yangilandi!")
    else:
        await cb.answer("O‘zgarish yo‘q.")


# ── Biomlar ──
def biomes_text() -> str:
    lines = []
    for w in WORLDS:
        rows = db.last_history(1, world=w)
        if rows:
            r = rows[0]
            lines.append(f"🌐 <b>{E(w)}</b>: {E(r['name'])} ({E(r['rarity'])}) — {ago_str(r['appeared_at'])}")
        else:
            lines.append(f"🌐 <b>{E(w)}</b>: hali paydo bo‘lmagan")
    return "🌐 | <b>BIOMLAR BO‘YICHA OXIRGI PAYDO BO‘LISHLAR:</b>\n\n<blockquote>" + "\n".join(lines) + "</blockquote>"


def biomes_kb() -> InlineKeyboardMarkup:
    rows, row = [], []
    for i, w in enumerate(WORLDS):
        row.append(InlineKeyboardButton(text=f"🌐 {w}", callback_data=f"bio:{i}"))
        if len(row) == 2:
            rows.append(row)
            row = []
    if row:
        rows.append(row)
    return InlineKeyboardMarkup(inline_keyboard=rows)


@router.message(F.text == BTN_BIOMES)
async def btn_biomes(message: Message) -> None:
    if not await guard(message):
        return
    await message.answer(biomes_text(), reply_markup=biomes_kb())


@router.callback_query(F.data.startswith("bio:"))
async def cb_biome(cb: CallbackQuery) -> None:
    try:
        world = WORLDS[int(cb.data.split(":")[1])]
    except (ValueError, IndexError):
        await cb.answer()
        return
    rows = db.last_history(8, world=world)
    if rows:
        body = "\n".join(
            f"🥚 {E(r['name'])} — ✨ {E(r['rarity'])} · 🕒 {ts_str(r['appeared_at'])} ({ago_str(r['appeared_at'])})"
            for r in rows
        )
    else:
        body = "Bu biomda hali paydo bo‘lishlar qayd etilmagan."
    kb = InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="⬅️ Biomlar", callback_data="bio_back")]]
    )
    await safe_edit(cb, f"🌐 | <b>{E(world).upper()} — oxirgi paydo bo‘lishlar:</b>\n\n<blockquote>{body}</blockquote>", kb)
    await cb.answer()


@router.callback_query(F.data == "bio_back")
async def cb_bio_back(cb: CallbackQuery) -> None:
    await safe_edit(cb, biomes_text(), biomes_kb())
    await cb.answer()


# ── Bot sozlamalari ──
def _count(sel: list) -> str:
    return f"{len(sel)} ta tanlangan" if sel else "barchasi"


def settings_text(user: dict) -> str:
    return (
        "⚙️ | <b>BOT SOZLAMALARI</b>\n\n<blockquote>"
        f"🔔 | Avto-stok: {'yoqilgan ✅' if user['auto'] else 'o‘chirilgan ❌'}\n"
        f"🥚 | Tuxumlar: {_count(user['eggs'])}\n"
        f"✨ | Noyoblik: {_count(user['rarities'])}\n"
        f"🌐 | Biomlar: {_count(user['biomes'])}\n"
        "🌍 | Til: 🇺🇿 O‘zbekcha"
        "</blockquote>\n"
        "ℹ️ | Filtr bo‘sh bo‘lsa — shu bo‘lim bo‘yicha barcha stoklar haqida xabar olasiz. "
        "Bir nechta bo‘limda tanlov bo‘lsa, hammasi bir vaqtda mos kelishi kerak."
    )


def settings_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🥚 Kerakli tuxumlar", callback_data="set:eggs")],
            [InlineKeyboardButton(text="✨ Noyoblik", callback_data="set:rar"),
             InlineKeyboardButton(text="🌐 Biomlar", callback_data="set:bio")],
            [InlineKeyboardButton(text="🌍 Til: 🇺🇿 O‘zbekcha", callback_data="set:lang")],
            [InlineKeyboardButton(text="🧹 Filtrlarni tozalash", callback_data="set:clear")],
        ]
    )


FILTERS = {  # kalit → (baza ustuni, variantlar, sarlavha)
    "e": ("eggs", EGG_NAMES, "🥚 | <b>Kerakli tuxumlarni tanlang:</b>"),
    "r": ("rarities", RARITIES, "✨ | <b>Noyoblik darajasini tanlang:</b>"),
    "b": ("biomes", WORLDS, "🌐 | <b>Biomlarni tanlang:</b>"),
}
SET_TO_FILTER = {"eggs": "e", "rar": "r", "bio": "b"}


def toggle_kb(key: str, selected: list) -> InlineKeyboardMarkup:
    _, options, _ = FILTERS[key]
    rows, row = [], []
    for i, opt in enumerate(options):
        mark = "✅" if opt in selected else "▫️"
        row.append(InlineKeyboardButton(text=f"{mark} {opt}", callback_data=f"tg:{key}:{i}"))
        if len(row) == 2:
            rows.append(row)
            row = []
    if row:
        rows.append(row)
    rows.append([InlineKeyboardButton(text="⬅️ Orqaga", callback_data="set:main")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


@router.message(F.text == BTN_SETTINGS)
async def btn_settings(message: Message) -> None:
    if not await guard(message):
        return
    user = db.get_user(message.from_user.id)
    await message.answer(settings_text(user), reply_markup=settings_kb())


@router.callback_query(F.data.startswith("set:"))
async def cb_settings(cb: CallbackQuery) -> None:
    uid = cb.from_user.id
    action = cb.data.split(":")[1]
    user = db.get_user(uid)

    if action == "main":
        await safe_edit(cb, settings_text(user), settings_kb())
        # «Stok» kartochkasidagi tugmadan kelsa ham, sozlamalar xuddi shu xabarda ochiladi
    elif action in SET_TO_FILTER:
        key = SET_TO_FILTER[action]
        col, _, title = FILTERS[key]
        await safe_edit(cb, title + "\n\nBelgilangan = bildirishnoma keladi.", toggle_kb(key, user[col]))
    elif action == "lang":
        await cb.answer("Hozircha faqat o‘zbek tili mavjud 🇺🇿", show_alert=True)
        return
    elif action == "clear":
        db.clear_filters(uid)
        await safe_edit(cb, settings_text(db.get_user(uid)), settings_kb())
        await cb.answer("🧹 Filtrlar tozalandi!")
        return
    await cb.answer()


@router.callback_query(F.data.startswith("tg:"))
async def cb_toggle(cb: CallbackQuery) -> None:
    try:
        _, key, idx = cb.data.split(":")
        col, options, title = FILTERS[key]
        value = options[int(idx)]
    except (ValueError, KeyError, IndexError):
        await cb.answer()
        return
    uid = cb.from_user.id
    selected = db.get_user(uid)[col]
    if value in selected:
        selected.remove(value)
    else:
        selected.append(value)
    db.set_filter(uid, col, selected)
    await safe_edit(cb, title + "\n\nBelgilangan = bildirishnoma keladi.", toggle_kb(key, selected))
    await cb.answer()


# ───────────────────────── AVTO-BILDIRISHNOMA ─────────────────────────
async def stock_watcher(bot: Bot) -> None:
    """Fon vazifasi: yangi stok paydo bo'lsa, mos foydalanuvchilarga xabar yuboradi."""
    first = await get_stock()
    if first:
        db.add_history(first)  # ishga tushganda eski stok haqida xabar yubormaslik uchun
    last_id = first.stock_id if first else None

    while True:
        await asyncio.sleep(POLL_SECONDS)
        st = await get_stock()
        if not st or st.stock_id == last_id:
            continue
        last_id = st.stock_id
        db.add_history(st)
        text = stock_card(st, "🔔 | <b>YANGI STOK!</b>")
        for user in db.auto_users():
            if not matches(user, st):
                continue
            try:
                await bot.send_message(user["user_id"], text, reply_markup=stock_kb())
            except TelegramForbiddenError:
                db.set_auto(user["user_id"], False)  # bot bloklangan
            except Exception as exc:  # noqa: BLE001
                log.warning("Xabar yuborilmadi (%s): %s", user["user_id"], exc)
            await asyncio.sleep(0.05)  # Telegram limitlari uchun


# ───────────── ZAXIRA (Telegram'ga) VA UXLAB QOLMASLIK ─────────────
import hashlib  # noqa: E402

from aiogram.types import BufferedInputFile  # noqa: E402

BACKUP_MINUTES = int(os.getenv("BACKUP_MINUTES", "10"))
BACKUP_NAME = "stok_db.json"
_backup_state = {"hash": "", "msg": None}


def db_dump() -> dict:
    return {
        "v": 1,
        "users": [dict(r) for r in db.c.execute("SELECT * FROM users")],
        "history": [dict(r) for r in db.c.execute("SELECT * FROM history ORDER BY id")],
    }


def db_restore(data: dict) -> int:
    n = 0
    for u in data.get("users", []):
        db.c.execute(
            "INSERT OR REPLACE INTO users(user_id,name,auto,eggs,rarities,biomes) VALUES(?,?,?,?,?,?)",
            (u["user_id"], u.get("name", ""), u.get("auto", 0),
             u.get("eggs", "[]"), u.get("rarities", "[]"), u.get("biomes", "[]")),
        )
        n += 1
    for h in data.get("history", []):
        db.c.execute(
            "INSERT OR IGNORE INTO history(stock_id,name,world,rarity,income,speed,appeared_at) "
            "VALUES(?,?,?,?,?,?,?)",
            (h["stock_id"], h["name"], h["world"], h["rarity"], h["income"], h["speed"], h["appeared_at"]),
        )
    db.c.commit()
    return n


async def restore_from_telegram(bot: Bot) -> None:
    """Ishga tushganda: egasi chatidagi qadalgan stok_db.json dan bazani tiklaydi."""
    if not OWNER_ID:
        return
    try:
        chat = await bot.get_chat(OWNER_ID)
        pm = chat.pinned_message
        if not pm or not pm.document or pm.document.file_name != BACKUP_NAME:
            log.info("Zaxira topilmadi (egasi chatida qadalgan %s yo‘q).", BACKUP_NAME)
            return
        buf = await bot.download(pm.document.file_id)
        n = db_restore(json.loads(buf.read().decode("utf-8")))
        _backup_state["msg"] = pm.message_id
        log.info("Zaxiradan tiklandi: %d foydalanuvchi.", n)
    except Exception as exc:  # noqa: BLE001
        log.warning("Zaxiradan tiklab bo‘lmadi: %s", exc)


async def backup_loop(bot: Bot) -> None:
    """Har BACKUP_MINUTES daqiqada baza o'zgargan bo'lsa — egasiga fayl yuboradi va qadaydi."""
    if not OWNER_ID:
        log.warning("OWNER_ID yo‘q — zaxira o‘chiq.")
        return
    while True:
        await asyncio.sleep(BACKUP_MINUTES * 60)
        try:
            raw = json.dumps(db_dump(), ensure_ascii=False).encode("utf-8")
            digest = hashlib.md5(raw).hexdigest()
            if digest == _backup_state["hash"]:
                continue
            msg = await bot.send_document(
                OWNER_ID, BufferedInputFile(raw, filename=BACKUP_NAME),
                caption="💾 | Zaxira nusxa", disable_notification=True,
            )
            try:
                await bot.pin_chat_message(OWNER_ID, msg.message_id, disable_notification=True)
            except Exception as exc:  # noqa: BLE001
                log.warning("Qadab bo‘lmadi: %s", exc)
            old = _backup_state["msg"]
            if old:
                try:
                    await bot.delete_message(OWNER_ID, old)
                except Exception:  # noqa: BLE001
                    pass
            _backup_state.update(hash=digest, msg=msg.message_id)
        except Exception as exc:  # noqa: BLE001
            log.warning("Zaxira yuborilmadi (egasi botga /start bosganmi?): %s", exc)


async def keepalive_loop() -> None:
    """Render bepul rejada uxlab qolmasligi uchun o'z manziliga har 4 daqiqada so'rov yuboradi."""
    url = os.getenv("RENDER_EXTERNAL_URL") or os.getenv("KEEPALIVE_URL")
    if not url:
        return
    import aiohttp

    while True:
        await asyncio.sleep(240)
        try:
            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=20)) as s:
                async with s.get(url) as r:
                    await r.read()
        except Exception as exc:  # noqa: BLE001
            log.warning("Keepalive xato: %s", exc)


# ───────────────────────── ISHGA TUSHIRISH ─────────────────────────
async def main() -> None:
    if not BOT_TOKEN:
        sys.exit("BOT_TOKEN topilmadi. .env faylini to‘ldiring (.env.example ga qarang).")
    load_emojis()
    runner = None
    if os.getenv("PORT"):  # Render "Web Service" uchun: kichik health-server (port ochiq tursin)
        from aiohttp import web

        async def ok(_request):
            return web.Response(text="OK")

        app = web.Application()
        app.router.add_get("/", ok)
        runner = web.AppRunner(app)
        await runner.setup()
        await web.TCPSite(runner, "0.0.0.0", int(os.environ["PORT"])).start()
    bot = PremiumBot(BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher()
    dp.include_router(router)
    await restore_from_telegram(bot)
    watcher = asyncio.create_task(stock_watcher(bot))
    extras = [asyncio.create_task(backup_loop(bot)), asyncio.create_task(keepalive_loop())]
    try:
        await bot.delete_webhook(drop_pending_updates=True)
        try:
            await bot.set_my_commands([
                BotCommand(command="start", description="Botni ishga tushirish"),
                BotCommand(command="stock", description="Joriy stokni ko‘rsatish"),
            ])
        except Exception as exc:  # noqa: BLE001
            log.warning("Buyruqlar o‘rnatilmadi: %s", exc)
        log.info("Bot ishga tushdi. Manba: %s", STOCK_SOURCE)
        await dp.start_polling(bot)
    finally:
        watcher.cancel()
        for t in extras:
            t.cancel()
        await bot.session.close()
        if runner:
            await runner.cleanup()


if __name__ == "__main__":
    asyncio.run(main())
