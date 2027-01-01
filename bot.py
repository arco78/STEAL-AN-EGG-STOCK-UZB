# -*- coding: utf-8 -*-
"""Steal an Egg stok boti (aiogram 3.x). Ishga tushirish: python bot.py"""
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
from datetime import datetime, timedelta, timezone
from pathlib import Path

import aiohttp
from aiohttp import web
from aiogram import Bot, Dispatcher, F, Router
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.exceptions import TelegramBadRequest, TelegramForbiddenError
from aiogram.filters import CommandStart
from aiogram.methods import EditMessageText, SendMessage, SendPhoto
from aiogram.types import (CallbackQuery, FSInputFile, InlineKeyboardButton,
                           InlineKeyboardMarkup, KeyboardButton, Message, ReplyKeyboardMarkup)


def load_env(path=".env"):
    p = Path(path)
    if p.exists():
        for line in p.read_text(encoding="utf-8").splitlines():
            if "=" in line and not line.strip().startswith("#"):
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


load_env()
env = lambda k, d="": os.getenv(k, d).strip()

BOT_TOKEN = env("BOT_TOKEN")
GAME_NAME = env("GAME_NAME", "Steal an Egg")


def chat_config(prefix, default_title, default_url=""):
    """URL yoki ID berilmagan bo'lsa, mavjud qiymatlardan topadi."""
    title, url, cid = env(prefix + "_TITLE"), env(prefix + "_URL"), env(prefix + "_ID")
    if title.startswith("http"):
        url, title = url or title, ""
    url = url or default_url
    m = re.fullmatch(r"https?://t\.me/([A-Za-z0-9_]{4,})/?", url)
    cid = cid or ("@" + m.group(1) if m else "")
    return {"id": cid, "url": url, "title": title or default_title}


CHATS = [
    ("📢", chat_config("CHANNEL", "Steal an Egg • Kanal")),
    ("👥", chat_config("CHAT", "Steal an Egg • Chat", "https://t.me/stealanegguzb_chat")),
]

# Majburiy /start bosiladigan botlar
REQUIRED_BOTS = {"musiqatashabot": env("BOT1_TOKEN"), "arco_ai_javob_bot": env("BOT2_TOKEN")}

BANNER_PATH = env("BANNER_PATH", "banner.jpg")
BANNER_URL = env("BANNER_URL")
STOCK_SOURCE = env("STOCK_SOURCE", "sim")
STOCK_API_URL = env("STOCK_API_URL")
STOCK_API_KEY = env("STOCK_API_KEY")
SIM_INTERVAL = int(env("SIM_INTERVAL", "300"))
POLL_SECONDS = int(env("POLL_SECONDS", "20"))
DB_PATH = env("DB_PATH", "bot.db")
OWNER_ID = int(env("OWNER_ID", "0") or 0)
EMOJI_FILE = env("EMOJI_FILE", "emojis.json")
TZ = timezone(timedelta(hours=5))
E = html.escape

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s: %(message)s")
log = logging.getLogger("stockbot")

# ─────────── KATALOG ───────────
RARITIES = ["COMMON", "RARE", "EPIC", "LEGENDARY", "MYTHIC", "SECRET"]
WEIGHT = dict(zip(RARITIES, [40, 25, 15, 10, 6, 4]))
CATALOG = [dict(zip(("name", "world", "rarity", "income", "speed"), row)) for row in [
    ("Basic Chick", "Farm", "COMMON", "$5K/s", "1K"),
    ("Meadow Fox", "Farm", "RARE", "$80K/s", "5K"),
    ("Sand Scarab", "Desert", "COMMON", "$12K/s", "2K"),
    ("Dune Sphinx", "Desert", "EPIC", "$3M/s", "40K"),
    ("Coral Turtle", "Ocean", "RARE", "$150K/s", "8K"),
    ("Abyss Leviathan", "Ocean", "LEGENDARY", "$90M/s", "2M"),
    ("Magma Drake", "Volcano", "EPIC", "$5M/s", "60K"),
    ("Inferno Phoenix", "Volcano", "MYTHIC", "$600M/s", "20M"),
    ("Star Jellyfish", "Aliens", "LEGENDARY", "$120M/s", "5M"),
    ("Nebula Wolf", "Aliens", "MYTHIC", "$800M/s", "40M"),
    ("Aurora Stag", "Aliens", "SECRET", "$1.2B/s", "150B"),
    ("Void Serpent", "Aliens", "SECRET", "$2.5B/s", "300B"),
]]
INDEX_HTML = Path(__file__).resolve().parent / "index.html"
# Bot va mini ilova bir xil katalogdan foydalansin
try:
    _found = re.search(r"^const CATALOG = (\[.*\]);", INDEX_HTML.read_text(encoding="utf-8"), re.M)
    CATALOG = json.loads(_found[1])
except (OSError, TypeError, ValueError):
    pass
GROUP_RARITIES = ["SECRET", "ETERNAL", "DIVINE"]  # guruhda faqat shular
RARITIES += ["ETERNAL", "DIVINE"]
WEIGHT.update(ETERNAL=2, DIVINE=1)
EGG_NAMES = [c["name"] for c in CATALOG]
WORLDS = sorted({c["world"] for c in CATALOG})

BTN_STOCK = "📊 | Stokni ko‘rish"
BTN_HISTORY = "🕒 | Stok tarixi"
BTN_AUTO = "🔔 | Avto-stoklar"
BTN_BIOMES = "🌐 | Biomlar"
BTN_SETTINGS = "⚙️ | Bot sozlamalari"


def kb(*rows):
    return InlineKeyboardMarkup(inline_keyboard=[list(r) for r in rows])


def btn(text, data=None, url=None):
    return InlineKeyboardButton(text=text, callback_data=data, url=url)


def pairs(buttons):
    return [buttons[i:i + 2] for i in range(0, len(buttons), 2)]


def main_menu():
    rows = [[BTN_STOCK, BTN_HISTORY], [BTN_AUTO, BTN_BIOMES], [BTN_SETTINGS]]
    return ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text=t) for t in r] for r in rows],
                               resize_keyboard=True)


# ─────────── STOK ───────────
def simulate_stock(slot=None):
    slot = int(time.time() // SIM_INTERVAL) if slot is None else slot
    item = random.Random(slot).choices(CATALOG, weights=[WEIGHT[c["rarity"]] for c in CATALOG])[0]
    start = slot * SIM_INTERVAL
    return {**item, "id": str(slot), "appeared_at": start, "expires_at": start + SIM_INTERVAL}


async def get_stock():
    try:
        if STOCK_SOURCE != "api" or not STOCK_API_URL:
            return simulate_stock()
        headers = {"Authorization": f"Bearer {STOCK_API_KEY}"} if STOCK_API_KEY else {}
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=10)) as s:
            async with s.get(STOCK_API_URL, headers=headers) as r:
                r.raise_for_status()
                d = await r.json()
        appeared = int(d.get("appeared_at", time.time()))
        return {
            "id": str(d.get("id", f"{d['name']}:{appeared}")), "name": str(d["name"]),
            "world": str(d.get("world", "Noma’lum")),
            "rarity": str(d.get("rarity", "COMMON")).upper(),
            "income": str(d.get("income", "—")), "speed": str(d.get("speed", "—")),
            "appeared_at": appeared, "expires_at": int(d.get("expires_at", appeared + 300)),
        }
    except Exception as exc:  # noqa: BLE001
        log.warning("Stok olishda xato: %s", type(exc).__name__)
        return None


# ─────────── BAZA ───────────
class DB:
    def __init__(self, path):
        self.c = sqlite3.connect(path, check_same_thread=False)
        self.c.row_factory = sqlite3.Row
        self.c.executescript("""
            CREATE TABLE IF NOT EXISTS users(user_id INTEGER PRIMARY KEY, name TEXT,
                auto INTEGER DEFAULT 0, eggs TEXT DEFAULT '[]',
                rarities TEXT DEFAULT '[]', biomes TEXT DEFAULT '[]');
            CREATE TABLE IF NOT EXISTS history(id INTEGER PRIMARY KEY AUTOINCREMENT,
                stock_id TEXT UNIQUE, name TEXT, world TEXT, rarity TEXT,
                income TEXT, speed TEXT, appeared_at INTEGER);
        """)

    def run(self, sql, args=()):
        cur = self.c.execute(sql, args)
        self.c.commit()
        return cur

    def upsert_user(self, uid, name):
        self.run("INSERT INTO users(user_id,name) VALUES(?,?) "
                 "ON CONFLICT(user_id) DO UPDATE SET name=excluded.name", (uid, name))

    def get_user(self, uid):
        self.run("INSERT OR IGNORE INTO users(user_id,name) VALUES(?, '')", (uid,))
        r = self.run("SELECT * FROM users WHERE user_id=?", (uid,)).fetchone()
        return {"user_id": uid, "auto": bool(r["auto"]),
                **{k: json.loads(r[k]) for k in ("eggs", "rarities", "biomes")}}

    def set_auto(self, uid, value):
        self.run("UPDATE users SET auto=? WHERE user_id=?", (int(value), uid))

    def set_filter(self, uid, col, values):
        assert col in ("eggs", "rarities", "biomes")
        self.run(f"UPDATE users SET {col}=? WHERE user_id=?", (json.dumps(values), uid))

    def add_history(self, st):
        self.run("INSERT OR IGNORE INTO history(stock_id,name,world,rarity,income,speed,appeared_at) "
                 "VALUES(?,?,?,?,?,?,?)", tuple(st[k] for k in
                 ("id", "name", "world", "rarity", "income", "speed", "appeared_at")))

    def history(self, limit=10, world=None):
        if world:
            return self.run("SELECT * FROM history WHERE world=? ORDER BY id DESC LIMIT ?",
                            (world, limit)).fetchall()
        return self.run("SELECT * FROM history ORDER BY id DESC LIMIT ?", (limit,)).fetchall()

    def auto_users(self):
        return [self.get_user(r["user_id"])
                for r in self.run("SELECT user_id FROM users WHERE auto=1").fetchall()]


db = DB(DB_PATH)


# ─────────── MAJBURIY /START VA OBUNA ───────────
async def bots_started(user_id):
    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=8)) as s:
        for name, token in REQUIRED_BOTS.items():
            if not token:
                log.warning("@%s tokeni yo‘q, tekshirilmadi", name)
                continue
            try:
                url = f"https://api.telegram.org/bot{token}/sendChatAction"
                async with s.post(url, json={"chat_id": user_id, "action": "typing"}) as r:
                    if r.status in (400, 403):
                        return False
                    if r.status != 200:
                        log.warning("@%s tekshiruvi: HTTP %s", name, r.status)
            except Exception as exc:  # noqa: BLE001
                log.warning("@%s tekshiruvi: %s", name, type(exc).__name__)
    return True


async def is_allowed(bot, user_id):
    if not await bots_started(user_id):
        return False
    for _, c in CHATS:
        if not c["id"]:
            continue
        chat_id = int(c["id"]) if c["id"].lstrip("-").isdigit() else c["id"]
        try:
            m = await bot.get_chat_member(chat_id, user_id)
        except Exception as exc:  # noqa: BLE001
            log.warning("getChatMember(%s): %s (bot adminmi?)", c["id"], exc)
            return False
        if m.status in ("left", "kicked"):
            return False
        if m.status == "restricted" and not getattr(m, "is_member", True):
            return False
    return True


def gate_text():
    return ("🛡️ | <b>OBUNA TALAB ETILADI</b>\n\n"
            "<blockquote>ℹ️ | Ikkala botga /start bosing, kanal va chatga obuna bo‘ling, "
            "keyin «Obunani tekshirish» tugmasini bosing.</blockquote>")


def gate_kb():
    rows = [[btn(f"🤖 | @{n} ga /start", url=f"https://t.me/{n}?start=1")] for n in REQUIRED_BOTS]
    rows += [[btn(f"{icon} | {c['title']}", url=c["url"])]
             for icon, c in CHATS if c["url"].startswith("https://")]
    rows.append([btn("✅ | Obunani tekshirish", "chk_sub")])
    return kb(*rows)


# ─────────── MATNLAR ───────────
def ts(t):
    return datetime.fromtimestamp(t, TZ).strftime("%H:%M:%S")


def ago(t):
    d = max(0, int(time.time()) - int(t))
    if d < 60:
        return "hozirgina"
    if d < 3600:
        return f"{d // 60} daq oldin"
    if d < 86400:
        return f"{d // 3600} soat oldin"
    return f"{d // 86400} kun oldin"


def welcome_text():
    return ("<b>Bot nimalarga qodir?</b>\n\n"
            f"👋 | Salom, men {E(GAME_NAME)} stoklarini kuzatib boraman 🥚\n\n"
            "⚙️ | Filtrlarni o‘zingizga moslang va stokda sizga kerakli tuxum "
            "paydo bo‘lganda bildirishnoma oling!")


def menu_text(user):
    name = f"@{user.username}" if user.username else user.full_name
    return (f"Salom <b>{E(name)}</b>, {E(GAME_NAME)} stok botiga xush kelibsiz 🥚\n\n"
            "<blockquote>📊 | Joriy stok\n🕒 | Stok tarixi\n🔔 | Avto-bildirishnoma\n"
            "🌐 | Biomlar\n⚙️ | Filtr sozlamalari</blockquote>\n"
            "Pastdagi tugmalardan foydalaning 👇")


def stock_card(st, title="📊 | <b>O‘YINDAGI JORIY STOK:</b>"):
    left = math.ceil((st["expires_at"] - time.time()) / 60)
    return (f"{title}\n\n<blockquote>🥚 | Paydo bo‘ldi: {E(st['name'])}\n"
            f"🌐 | Dunyo: {E(st['world'])}\n✨ | Noyoblik: {E(st['rarity'])}\n"
            f"⏱️ | Xaritada: {f'{left} daq' if left > 0 else 'tugagan'}\n"
            f"💰 | Daromad: ~{E(st['income'])}\n👟 | Tezlik: {E(st['speed'])}</blockquote>\n"
            f"🕒 | Yangilangan: {ts(time.time())}")


def stock_kb():
    return kb([btn("🔄 Yangilash", "refresh")], [btn("⚙️ Bot sozlamalari", "set:main")])


def history_lines(rows):
    return "\n".join(f"🥚 {E(r['name'])} — {E(r['rarity'])} · 🌐 {E(r['world'])} · "
                     f"🕒 {ts(r['appeared_at'])} ({ago(r['appeared_at'])})" for r in rows)


def history_text():
    return ("🕒 | <b>STOK TARIXI:</b>\n\n<blockquote>"
            + (history_lines(db.history(10)) or "Hozircha tarix bo‘sh.") + "</blockquote>")


def history_kb():
    return kb([btn("🔄 Yangilash", "hist_refresh")])


def biomes_text():
    lines = []
    for w in WORLDS:
        rows = db.history(1, w)
        last = (f"{E(rows[0]['name'])} — {ago(rows[0]['appeared_at'])}"
                if rows else "hali paydo bo‘lmagan")
        lines.append(f"🌐 <b>{E(w)}</b>: {last}")
    return "🌐 | <b>BIOMLAR:</b>\n\n<blockquote>" + "\n".join(lines) + "</blockquote>"


def biomes_kb():
    return kb(*pairs([btn(f"🌐 {w}", f"bio:{i}") for i, w in enumerate(WORLDS)]))


def settings_text(user):
    count = lambda x: f"{len(x)} ta tanlangan" if x else "barchasi"
    return ("⚙️ | <b>BOT SOZLAMALARI</b>\n\n<blockquote>"
            f"🔔 | Avto-stok: {'yoqilgan ✅' if user['auto'] else 'o‘chirilgan ❌'}\n"
            f"🥚 | Tuxumlar: {count(user['eggs'])}\n✨ | Noyoblik: {count(user['rarities'])}\n"
            f"🌐 | Biomlar: {count(user['biomes'])}</blockquote>")


def settings_kb():
    return kb([btn("🥚 Kerakli tuxumlar", "set:e")],
              [btn("✨ Noyoblik", "set:r"), btn("🌐 Biomlar", "set:b")],
              [btn("🧹 Filtrlarni tozalash", "set:clear")])


FILTERS = {"e": ("eggs", EGG_NAMES, "🥚 | <b>Tuxumlarni tanlang:</b>"),
           "r": ("rarities", RARITIES, "✨ | <b>Noyoblikni tanlang:</b>"),
           "b": ("biomes", WORLDS, "🌐 | <b>Biomlarni tanlang:</b>")}


def toggle_kb(key, selected):
    buttons = [btn(f"{'✅' if o in selected else '▫️'} {o}", f"tg:{key}:{i}")
               for i, o in enumerate(FILTERS[key][1])]
    return kb(*pairs(buttons), [btn("⬅️ Orqaga", "set:main")])


# ─────────── PREMIUM EMOJI ───────────
VS16 = "\ufe0f"
emoji_map = {}


def load_emojis():
    emoji_map.clear()
    try:
        data = json.loads(Path(EMOJI_FILE).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return
    for k, v in data.items():
        base = k.replace(VS16, "")
        if base and str(v).isdigit():
            emoji_map[base] = emoji_map[base + VS16] = str(v)


def px(text):
    if not text or not emoji_map:
        return text
    pattern = "|".join(map(re.escape, sorted(emoji_map, key=len, reverse=True)))
    return re.sub(pattern, lambda m: f'<tg-emoji emoji-id="{emoji_map[m[0]]}">{m[0]}</tg-emoji>', text)


class PremiumBot(Bot):
    async def __call__(self, method, request_timeout=None):
        if isinstance(method, (SendMessage, EditMessageText)) and method.text:
            method.text = px(method.text)
        elif isinstance(method, SendPhoto) and isinstance(method.caption, str):
            method.caption = px(method.caption)
        return await super().__call__(method, request_timeout)


# ─────────── HANDLERLAR ───────────
router = Router()


async def safe_edit(cb, text, markup):
    try:
        await cb.message.edit_text(text, reply_markup=markup)
        return True
    except TelegramBadRequest as exc:
        if "message is not modified" in str(exc):
            return False
        raise


async def guard(message):
    db.upsert_user(message.from_user.id, message.from_user.full_name)
    if await is_allowed(message.bot, message.from_user.id):
        return True
    await message.answer(gate_text(), reply_markup=gate_kb())
    return False


@router.message(lambda m: bool(m.from_user and m.from_user.id == OWNER_ID and m.entities
                               and any(e.type == "custom_emoji" for e in m.entities)))
async def capture_emoji(message: Message):
    p = Path(EMOJI_FILE)
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        data = {}
    for e in message.entities:
        if e.type == "custom_emoji":
            data[e.extract_from(message.text).replace(VS16, "")] = e.custom_emoji_id
    p.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    load_emojis()
    await message.answer("✅ Saqlandi.")


@router.message(CommandStart())
async def cmd_start(message: Message):
    u = message.from_user
    db.upsert_user(u.id, u.full_name)
    photo = FSInputFile(BANNER_PATH) if Path(BANNER_PATH).is_file() else BANNER_URL
    try:
        if photo:
            await message.answer_photo(photo, caption=welcome_text())
        else:
            await message.answer(welcome_text())
    except TelegramBadRequest:
        await message.answer(welcome_text())
    if await is_allowed(message.bot, u.id):
        await message.answer(menu_text(u), reply_markup=main_menu())
    else:
        await message.answer(gate_text(), reply_markup=gate_kb())


@router.callback_query(F.data == "chk_sub")
async def cb_check(cb: CallbackQuery):
    if not await is_allowed(cb.bot, cb.from_user.id):
        await cb.answer("❌ Ikkala botga /start bosing va obuna bo‘ling!", show_alert=True)
        return
    await cb.answer("✅ Tasdiqlandi!")
    try:
        await cb.message.delete()
    except TelegramBadRequest:
        pass
    await cb.message.answer(menu_text(cb.from_user), reply_markup=main_menu())


def last_of(rarity):
    if STOCK_SOURCE == "api" and STOCK_API_URL:
        row = db.run("SELECT * FROM history WHERE rarity=? ORDER BY appeared_at DESC LIMIT 1",
                     (rarity,)).fetchone()
        return dict(row) if row else None
    slot = int(time.time() // SIM_INTERVAL)
    for i in range(3000):
        st = simulate_stock(slot - i)
        if st["rarity"] == rarity:
            return st
    return None


async def group_stock_text():
    st = await get_stock()
    if st:
        db.add_history(st)
    blocks = []
    for rarity in GROUP_RARITIES:
        r = last_of(rarity)
        if r:
            blocks.append(f"✨ <b>{rarity}</b>\n🥚 {E(r['name'])} · 🌐 {E(r['world'])}\n"
                          f"💰 ~{E(r['income'])} · 👟 {E(r['speed'])}\n"
                          f"🕒 {ts(r['appeared_at'])} ({ago(r['appeared_at'])})")
        else:
            blocks.append(f"✨ <b>{rarity}</b>\nHali chiqmagan.")
    return ("📊 | <b>SECRET / ETERNAL / DIVINE STOK:</b>\n\n<blockquote>"
            + "\n\n".join(blocks) + "</blockquote>\n"
            + f"🕒 | Yangilangan: {ts(time.time())}")


def group_kb():
    return kb([btn("🔄 Yangilash", "refresh")])


def is_group_stock(m):
    text = (m.text or "").strip()
    return m.chat.type != "private" and (
        text == BTN_STOCK or text.lower().split("@")[0].lstrip("/") in ("stock", "stok"))


@router.message(is_group_stock)
async def group_stock(message: Message):
    if not await is_allowed(message.bot, message.from_user.id):
        me = await message.bot.get_me()
        await message.reply("🚀 | Avval botga kirib /start bosing.", reply_markup=kb(
            [btn("🚀 | Botga kirish", url=f"https://t.me/{me.username}?start=1")]))
        return
    await message.reply(await group_stock_text(), reply_markup=group_kb())


@router.message(F.text == BTN_STOCK)
async def show_stock(message: Message):
    if not await guard(message):
        return
    st = await get_stock()
    if not st:
        await message.answer("⚠️ | Stok olinmadi, keyinroq urinib ko‘ring.")
        return
    db.add_history(st)
    await message.answer(stock_card(st), reply_markup=stock_kb())


@router.message(F.text == BTN_HISTORY)
async def show_history(message: Message):
    if not await guard(message):
        return
    st = await get_stock()
    if st:
        db.add_history(st)
    await message.answer(history_text(), reply_markup=history_kb())


@router.message(F.text == BTN_AUTO)
async def toggle_auto(message: Message):
    if not await guard(message):
        return
    on = not db.get_user(message.from_user.id)["auto"]
    db.set_auto(message.from_user.id, on)
    await message.answer("🔔 | Avto-stok yoqildi!" if on else "🔕 | Avto-stok o‘chirildi.")


@router.message(F.text == BTN_BIOMES)
async def show_biomes(message: Message):
    if await guard(message):
        await message.answer(biomes_text(), reply_markup=biomes_kb())


@router.message(F.text == BTN_SETTINGS)
async def show_settings(message: Message):
    if await guard(message):
        await message.answer(settings_text(db.get_user(message.from_user.id)),
                             reply_markup=settings_kb())


@router.callback_query()
async def callbacks(cb: CallbackQuery):
    uid, data = cb.from_user.id, cb.data or ""
    if not await is_allowed(cb.bot, uid):
        await cb.answer("❌ Avval botlarga /start bosing va obuna bo‘ling!", show_alert=True)
        return
    note = None
    if data in ("refresh", "hist_refresh"):
        st = await get_stock()
        if not st:
            await cb.answer("⚠️ Stok olinmadi.", show_alert=True)
            return
        db.add_history(st)
        if data == "hist_refresh":
            args = (history_text(), history_kb())
        elif cb.message.chat.type != "private":
            args = (await group_stock_text(), group_kb())
        else:
            args = (stock_card(st), stock_kb())
        note = "🔄 Yangilandi!" if await safe_edit(cb, *args) else "O‘zgarish yo‘q."
    elif data.startswith("bio:") and data[4:].isdigit() and int(data[4:]) < len(WORLDS):
        world = WORLDS[int(data[4:])]
        body = history_lines(db.history(8, world)) or "Hali paydo bo‘lmagan."
        await safe_edit(cb, f"🌐 | <b>{E(world).upper()}</b>\n\n<blockquote>{body}</blockquote>",
                        kb([btn("⬅️ Biomlar", "bio_back")]))
    elif data == "bio_back":
        await safe_edit(cb, biomes_text(), biomes_kb())
    elif data.startswith("set:"):
        key = data[4:]
        if key in FILTERS:
            col, _, title = FILTERS[key]
            await safe_edit(cb, title, toggle_kb(key, db.get_user(uid)[col]))
        else:
            if key == "clear":
                for col, _, _ in FILTERS.values():
                    db.set_filter(uid, col, [])
                note = "🧹 Tozalandi!"
            await safe_edit(cb, settings_text(db.get_user(uid)), settings_kb())
    elif data.startswith("tg:"):
        try:
            _, key, idx = data.split(":")
            col, options, title = FILTERS[key]
            value = options[int(idx)]
        except (ValueError, KeyError, IndexError):
            await cb.answer()
            return
        selected = db.get_user(uid)[col]
        selected.remove(value) if value in selected else selected.append(value)
        db.set_filter(uid, col, selected)
        await safe_edit(cb, title, toggle_kb(key, selected))
    await cb.answer(note)


# ─────────── ISHGA TUSHIRISH ───────────
async def stock_watcher(bot):
    first = await get_stock()
    last_id = first["id"] if first else None
    while True:
        await asyncio.sleep(POLL_SECONDS)
        st = await get_stock()
        if not st or st["id"] == last_id:
            continue
        last_id = st["id"]
        db.add_history(st)
        for user in db.auto_users():
            if not all(not user[col] or st[key] in user[col] for col, key in
                       (("eggs", "name"), ("rarities", "rarity"), ("biomes", "world"))):
                continue
            try:
                await bot.send_message(user["user_id"], stock_card(st, "🔔 | <b>YANGI STOK!</b>"),
                                       reply_markup=stock_kb())
            except TelegramForbiddenError:
                db.set_auto(user["user_id"], False)
            except Exception as exc:  # noqa: BLE001
                log.warning("Xabar yuborilmadi: %s", exc)
            await asyncio.sleep(0.05)


async def start_web():
    if not os.getenv("PORT"):
        return
    app = web.Application()

    async def health(_):
        return web.Response(text="ok")

    async def index(_):
        if not INDEX_HTML.is_file():
            return web.Response(text="index.html topilmadi", status=404)
        return web.FileResponse(INDEX_HTML, headers={"Cache-Control": "no-store"})

    async def api_stock(_):
        st = await get_stock()
        return web.json_response(st) if st else web.json_response({}, status=503)

    async def api_history(_):
        if STOCK_SOURCE == "api" and STOCK_API_URL:
            items = [dict(r) for r in db.history(60)]
        else:
            slot = int(time.time() // SIM_INTERVAL)
            items = [simulate_stock(slot - i) for i in range(60)]
        return web.json_response({"items": items})

    async def api_config(_):
        return web.json_response({
            "rarity_order": ["DIVINE", "ETERNAL", "SECRET", "MYTHIC", "LEGENDARY",
                             "EPIC", "RARE", "COMMON"],
            "min_rarity_app": "COMMON", "show_below_threshold": True})

    app.router.add_get("/", index)
    app.router.add_get("/index.html", index)
    app.router.add_get("/api/stock", api_stock)
    app.router.add_get("/api/history", api_history)
    app.router.add_get("/api/config", api_config)
    app.router.add_get("/health", health)
    runner = web.AppRunner(app)
    await runner.setup()
    await web.TCPSite(runner, "0.0.0.0", int(os.environ["PORT"])).start()


async def main():
    if not BOT_TOKEN:
        sys.exit("BOT_TOKEN topilmadi.")
    load_emojis()
    await start_web()
    bot = PremiumBot(BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher()
    dp.include_router(router)
    watcher = asyncio.create_task(stock_watcher(bot))
    try:
        await bot.delete_webhook(drop_pending_updates=True)
        log.info("Bot ishga tushdi. Manba: %s", STOCK_SOURCE)
        await dp.start_polling(bot)
    finally:
        watcher.cancel()
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
