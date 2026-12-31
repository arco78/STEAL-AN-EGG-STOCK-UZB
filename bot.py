"""ARCO AI Yordamchi + Mini App + Soatchi AI moduli.
Faqat standart Python kutubxonasi (qo'shimcha paket shart emas).
"""
import base64
import datetime
import hashlib
import hmac
import html
import json
import os
import re
import threading
import time
import urllib.parse
import urllib.request
from zoneinfo import ZoneInfo
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

BOT_TOKEN = os.environ["BOT_TOKEN"]
GEMINI_KEY = os.environ["GEMINI_API_KEY"]
OWNER_ID = int(os.environ["OWNER_ID"])
MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite")
INFO = os.environ.get("OWNER_INFO", "Ega haqida ma'lumot berilmagan.")
OWNER_USERNAME = os.environ.get("OWNER_USERNAME", "@Ra1kxim")
DEFAULT_APP_URL = (
    os.environ.get("APP_URL")
    or os.environ.get("RENDER_EXTERNAL_URL")
    or ""
).rstrip("/")
PAUSE = 600
MAX_VOICE = 120
MARK = "⚙️SOZLAMA "
CONFIG_FILE = "config.json"
SOAT_FILE = "soat_users.json"
BOT_USERNAME = ""
SOAT_FONTS = {
    "std_0": ("0123456789", "", ""),
    "bold_0": ("𝟎𝟏𝟐𝟑𝟒𝟓𝟔𝟕𝟖𝟗", "", ""),
    "sans_0": ("𝟢𝟣𝟤𝟥𝟦𝟧𝟨𝟩𝟪𝟫", "", ""),
    "sbold_0": ("𝟬𝟭𝟮𝟯𝟰𝟱𝟲𝟳𝟴𝟵", "", ""),
    "dbl_0": ("𝟘𝟙𝟚𝟛𝟜𝟝𝟞𝟟𝟠𝟡", "", ""),
    "mono_0": ("𝟶𝟷𝟸𝟹𝟺𝟻𝟼𝟽𝟾𝟿", "", ""),
    "wide_0": ("０１２３４５６７８９", "", ""),
    "sup_0": ("⁰¹²³⁴⁵⁶⁷⁸⁹", "", ""),
    "circ_0": ("⓪①②③④⑤⑥⑦⑧⑨", "", ""),
    "dark_0": ("⓿❶❷❸❹❺❻❼❽❾", "", ""),
    "std_1": ("0123456789", "『", "』"),
    "bold_1": ("𝟎𝟏𝟐𝟑𝟒𝟓𝟔𝟕𝟖𝟗", "『", "』"),
    "sans_1": ("𝟢𝟣𝟤𝟥𝟦𝟧𝟨𝟩𝟪𝟫", "『", "』"),
    "sbold_1": ("𝟬𝟭𝟮𝟯𝟰𝟱𝟲𝟳𝟴𝟵", "『", "』"),
    "dbl_1": ("𝟘𝟙𝟚𝟛𝟜𝟝𝟞𝟟𝟠𝟡", "『", "』"),
    "mono_1": ("𝟶𝟷𝟸𝟹𝟺𝟻𝟼𝟽𝟾𝟿", "『", "』"),
    "wide_1": ("０１２３４５６７８９", "『", "』"),
    "sup_1": ("⁰¹²³⁴⁵⁶⁷⁸⁹", "『", "』"),
    "circ_1": ("⓪①②③④⑤⑥⑦⑧⑨", "『", "』"),
    "dark_1": ("⓿❶❷❸❹❺❻❼❽❾", "『", "』"),
    "std_2": ("0123456789", "【", "】"),
    "bold_2": ("𝟎𝟏𝟐𝟑𝟒𝟓𝟔𝟕𝟖𝟗", "【", "】"),
    "sans_2": ("𝟢𝟣𝟤𝟥𝟦𝟧𝟨𝟩𝟪𝟫", "【", "】"),
    "sbold_2": ("𝟬𝟭𝟮𝟯𝟰𝟱𝟲𝟳𝟴𝟵", "【", "】"),
    "dbl_2": ("𝟘𝟙𝟚𝟛𝟜𝟝𝟞𝟟𝟠𝟡", "【", "】"),
    "mono_2": ("𝟶𝟷𝟸𝟹𝟺𝟻𝟼𝟽𝟾𝟿", "【", "】"),
    "wide_2": ("０１２３４５６７８９", "【", "】"),
    "sup_2": ("⁰¹²³⁴⁵⁶⁷⁸⁹", "【", "】"),
    "circ_2": ("⓪①②③④⑤⑥⑦⑧⑨", "【", "】"),
    "dark_2": ("⓿❶❷❸❹❺❻❼❽❾", "【", "】"),
    "std_3": ("0123456789", "《", "》"),
    "bold_3": ("𝟎𝟏𝟐𝟑𝟒𝟓𝟔𝟕𝟖𝟗", "《", "》"),
    "sans_3": ("𝟢𝟣𝟤𝟥𝟦𝟧𝟨𝟩𝟪𝟫", "《", "》"),
    "sbold_3": ("𝟬𝟭𝟮𝟯𝟰𝟱𝟲𝟳𝟴𝟵", "《", "》"),
    "dbl_3": ("𝟘𝟙𝟚𝟛𝟜𝟝𝟞𝟟𝟠𝟡", "《", "》"),
    "mono_3": ("𝟶𝟷𝟸𝟹𝟺𝟻𝟼𝟽𝟾𝟿", "《", "》"),
    "wide_3": ("０１２３４５６７８９", "《", "》"),
    "sup_3": ("⁰¹²³⁴⁵⁶⁷⁸⁹", "《", "》"),
    "circ_3": ("⓪①②③④⑤⑥⑦⑧⑨", "《", "》"),
    "dark_3": ("⓿❶❷❸❹❺❻❼❽❾", "《", "》"),
    "std_4": ("0123456789", "｢", "｣"),
    "bold_4": ("𝟎𝟏𝟐𝟑𝟒𝟓𝟔𝟕𝟖𝟗", "｢", "｣"),
    "sans_4": ("𝟢𝟣𝟤𝟥𝟦𝟧𝟨𝟩𝟪𝟫", "｢", "｣"),
    "sbold_4": ("𝟬𝟭𝟮𝟯𝟰𝟱𝟲𝟳𝟴𝟵", "｢", "｣"),
    "dbl_4": ("𝟘𝟙𝟚𝟛𝟜𝟝𝟞𝟟𝟠𝟡", "｢", "｣"),
    "mono_4": ("𝟶𝟷𝟸𝟹𝟺𝟻𝟼𝟽𝟾𝟿", "｢", "｣"),
    "wide_4": ("０１２３４５６７８９", "｢", "｣"),
    "sup_4": ("⁰¹²³⁴⁵⁶⁷⁸⁹", "｢", "｣"),
    "circ_4": ("⓪①②③④⑤⑥⑦⑧⑨", "｢", "｣"),
    "dark_4": ("⓿❶❷❸❹❺❻❼❽❾", "｢", "｣"),
    "std_5": ("0123456789", "|", "|"),
    "bold_5": ("𝟎𝟏𝟐𝟑𝟒𝟓𝟔𝟕𝟖𝟗", "|", "|"),
    "sans_5": ("𝟢𝟣𝟤𝟥𝟦𝟧𝟨𝟩𝟪𝟫", "|", "|"),
    "sbold_5": ("𝟬𝟭𝟮𝟯𝟰𝟱𝟲𝟳𝟴𝟵", "|", "|"),
    "dbl_5": ("𝟘𝟙𝟚𝟛𝟜𝟝𝟞𝟟𝟠𝟡", "|", "|"),
    "mono_5": ("𝟶𝟷𝟸𝟹𝟺𝟻𝟼𝟽𝟾𝟿", "|", "|"),
    "wide_5": ("０１２３４５６７８９", "|", "|"),
    "sup_5": ("⁰¹²³⁴⁵⁶⁷⁸⁹", "|", "|"),
    "circ_5": ("⓪①②③④⑤⑥⑦⑧⑨", "|", "|"),
    "dark_5": ("⓿❶❷❸❹❺❻❼❽❾", "|", "|"),
    "std_6": ("0123456789", "✦ ", " ✦"),
    "bold_6": ("𝟎𝟏𝟐𝟑𝟒𝟓𝟔𝟕𝟖𝟗", "✦ ", " ✦"),
    "sans_6": ("𝟢𝟣𝟤𝟥𝟦𝟧𝟨𝟩𝟪𝟫", "✦ ", " ✦"),
    "sbold_6": ("𝟬𝟭𝟮𝟯𝟰𝟱𝟲𝟳𝟴𝟵", "✦ ", " ✦"),
    "dbl_6": ("𝟘𝟙𝟚𝟛𝟜𝟝𝟞𝟟𝟠𝟡", "✦ ", " ✦"),
    "mono_6": ("𝟶𝟷𝟸𝟹𝟺𝟻𝟼𝟽𝟾𝟿", "✦ ", " ✦"),
    "wide_6": ("０１２３４５６７８９", "✦ ", " ✦"),
    "sup_6": ("⁰¹²³⁴⁵⁶⁷⁸⁹", "✦ ", " ✦"),
    "circ_6": ("⓪①②③④⑤⑥⑦⑧⑨", "✦ ", " ✦"),
    "dark_6": ("⓿❶❷❸❹❺❻❼❽❾", "✦ ", " ✦"),
    "std_7": ("0123456789", "♛ ", ""),
    "bold_7": ("𝟎𝟏𝟐𝟑𝟒𝟓𝟔𝟕𝟖𝟗", "♛ ", ""),
    "sans_7": ("𝟢𝟣𝟤𝟥𝟦𝟧𝟨𝟩𝟪𝟫", "♛ ", ""),
    "sbold_7": ("𝟬𝟭𝟮𝟯𝟰𝟱𝟲𝟳𝟴𝟵", "♛ ", ""),
    "dbl_7": ("𝟘𝟙𝟚𝟛𝟜𝟝𝟞𝟟𝟠𝟡", "♛ ", ""),
    "mono_7": ("𝟶𝟷𝟸𝟹𝟺𝟻𝟼𝟽𝟾𝟿", "♛ ", ""),
    "wide_7": ("０１２３４５６７８９", "♛ ", ""),
    "sup_7": ("⁰¹²³⁴⁵⁶⁷⁸⁹", "♛ ", ""),
    "circ_7": ("⓪①②③④⑤⑥⑦⑧⑨", "♛ ", ""),
    "dark_7": ("⓿❶❷❸❹❺❻❼❽❾", "♛ ", ""),
    "std_8": ("0123456789", "乡 ", " 乡"),
    "bold_8": ("𝟎𝟏𝟐𝟑𝟒𝟓𝟔𝟕𝟖𝟗", "乡 ", " 乡"),
    "sans_8": ("𝟢𝟣𝟤𝟥𝟦𝟧𝟨𝟩𝟪𝟫", "乡 ", " 乡"),
    "sbold_8": ("𝟬𝟭𝟮𝟯𝟰𝟱𝟲𝟳𝟴𝟵", "乡 ", " 乡"),
    "dbl_8": ("𝟘𝟙𝟚𝟛𝟜𝟝𝟞𝟟𝟠𝟡", "乡 ", " 乡"),
    "mono_8": ("𝟶𝟷𝟸𝟹𝟺𝟻𝟼𝟽𝟾𝟿", "乡 ", " 乡"),
    "wide_8": ("０１２３４５６７８９", "乡 ", " 乡"),
    "sup_8": ("⁰¹²³⁴⁵⁶⁷⁸⁹", "乡 ", " 乡"),
    "circ_8": ("⓪①②③④⑤⑥⑦⑧⑨", "乡 ", " 乡"),
    "dark_8": ("⓿❶❷❸❹❺❻❼❽❾", "乡 ", " 乡"),
    "std_9": ("0123456789", "◈ ", ""),
    "bold_9": ("𝟎𝟏𝟐𝟑𝟒𝟓𝟔𝟕𝟖𝟗", "◈ ", ""),
    "sans_9": ("𝟢𝟣𝟤𝟥𝟦𝟧𝟨𝟩𝟪𝟫", "◈ ", ""),
    "sbold_9": ("𝟬𝟭𝟮𝟯𝟰𝟱𝟲𝟳𝟴𝟵", "◈ ", ""),
    "dbl_9": ("𝟘𝟙𝟚𝟛𝟜𝟝𝟞𝟟𝟠𝟡", "◈ ", ""),
    "mono_9": ("𝟶𝟷𝟸𝟹𝟺𝟻𝟼𝟽𝟾𝟿", "◈ ", ""),
    "wide_9": ("０１２３４５６７８９", "◈ ", ""),
    "sup_9": ("⁰¹²³⁴⁵⁶⁷⁸⁹", "◈ ", ""),
    "circ_9": ("⓪①②③④⑤⑥⑦⑧⑨", "◈ ", ""),
    "dark_9": ("⓿❶❷❸❹❺❻❼❽❾", "◈ ", ""),
    "std_10": ("0123456789", "「", "」"),
    "bold_10": ("𝟎𝟏𝟐𝟑𝟒𝟓𝟔𝟕𝟖𝟗", "「", "」"),
    "sans_10": ("𝟢𝟣𝟤𝟥𝟦𝟧𝟨𝟩𝟪𝟫", "「", "」"),
    "sbold_10": ("𝟬𝟭𝟮𝟯𝟰𝟱𝟲𝟳𝟴𝟵", "「", "」"),
    "dbl_10": ("𝟘𝟙𝟚𝟛𝟜𝟝𝟞𝟟𝟠𝟡", "「", "」"),
    "mono_10": ("𝟶𝟷𝟸𝟹𝟺𝟻𝟼𝟽𝟾𝟿", "「", "」"),
    "wide_10": ("０１２３４５６７８９", "「", "」"),
    "sup_10": ("⁰¹²³⁴⁵⁶⁷⁸⁹", "「", "」"),
    "circ_10": ("⓪①②③④⑤⑥⑦⑧⑨", "「", "」"),
    "dark_10": ("⓿❶❷❸❹❺❻❼❽❾", "「", "」"),
    "std_11": ("0123456789", "〔", "〕"),
    "bold_11": ("𝟎𝟏𝟐𝟑𝟒𝟓𝟔𝟕𝟖𝟗", "〔", "〕"),
    "sans_11": ("𝟢𝟣𝟤𝟥𝟦𝟧𝟨𝟩𝟪𝟫", "〔", "〕"),
    "sbold_11": ("𝟬𝟭𝟮𝟯𝟰𝟱𝟲𝟳𝟴𝟵", "〔", "〕"),
    "dbl_11": ("𝟘𝟙𝟚𝟛𝟜𝟝𝟞𝟟𝟠𝟡", "〔", "〕"),
    "mono_11": ("𝟶𝟷𝟸𝟹𝟺𝟻𝟼𝟽𝟾𝟿", "〔", "〕"),
    "wide_11": ("０１２３４５６７８９", "〔", "〕"),
    "sup_11": ("⁰¹²³⁴⁵⁶⁷⁸⁹", "〔", "〕"),
    "circ_11": ("⓪①②③④⑤⑥⑦⑧⑨", "〔", "〕"),
    "dark_11": ("⓿❶❷❸❹❺❻❼❽❾", "〔", "〕"),
    "std_12": ("0123456789", "〈", "〉"),
    "bold_12": ("𝟎𝟏𝟐𝟑𝟒𝟓𝟔𝟕𝟖𝟗", "〈", "〉"),
    "sans_12": ("𝟢𝟣𝟤𝟥𝟦𝟧𝟨𝟩𝟪𝟫", "〈", "〉"),
    "sbold_12": ("𝟬𝟭𝟮𝟯𝟰𝟱𝟲𝟳𝟴𝟵", "〈", "〉"),
    "dbl_12": ("𝟘𝟙𝟚𝟛𝟜𝟝𝟞𝟟𝟠𝟡", "〈", "〉"),
    "mono_12": ("𝟶𝟷𝟸𝟹𝟺𝟻𝟼𝟽𝟾𝟿", "〈", "〉"),
    "wide_12": ("０１２３４５６７８９", "〈", "〉"),
    "sup_12": ("⁰¹²³⁴⁵⁶⁷⁸⁹", "〈", "〉"),
    "circ_12": ("⓪①②③④⑤⑥⑦⑧⑨", "〈", "〉"),
    "dark_12": ("⓿❶❷❸❹❺❻❼❽❾", "〈", "〉"),
    "std_13": ("0123456789", "⟦", "⟧"),
    "bold_13": ("𝟎𝟏𝟐𝟑𝟒𝟓𝟔𝟕𝟖𝟗", "⟦", "⟧"),
    "sans_13": ("𝟢𝟣𝟤𝟥𝟦𝟧𝟨𝟩𝟪𝟫", "⟦", "⟧"),
    "sbold_13": ("𝟬𝟭𝟮𝟯𝟰𝟱𝟲𝟳𝟴𝟵", "⟦", "⟧"),
    "dbl_13": ("𝟘𝟙𝟚𝟛𝟜𝟝𝟞𝟟𝟠𝟡", "⟦", "⟧"),
    "mono_13": ("𝟶𝟷𝟸𝟹𝟺𝟻𝟼𝟽𝟾𝟿", "⟦", "⟧"),
    "wide_13": ("０１２３４５６７８９", "⟦", "⟧"),
    "sup_13": ("⁰¹²³⁴⁵⁶⁷⁸⁹", "⟦", "⟧"),
    "circ_13": ("⓪①②③④⑤⑥⑦⑧⑨", "⟦", "⟧"),
    "dark_13": ("⓿❶❷❸❹❺❻❼❽❾", "⟦", "⟧"),
    "std_14": ("0123456789", "⟨", "⟩"),
    "bold_14": ("𝟎𝟏𝟐𝟑𝟒𝟓𝟔𝟕𝟖𝟗", "⟨", "⟩"),
    "sans_14": ("𝟢𝟣𝟤𝟥𝟦𝟧𝟨𝟩𝟪𝟫", "⟨", "⟩"),
    "sbold_14": ("𝟬𝟭𝟮𝟯𝟰𝟱𝟲𝟳𝟴𝟵", "⟨", "⟩"),
    "dbl_14": ("𝟘𝟙𝟚𝟛𝟜𝟝𝟞𝟟𝟠𝟡", "⟨", "⟩"),
    "mono_14": ("𝟶𝟷𝟸𝟹𝟺𝟻𝟼𝟽𝟾𝟿", "⟨", "⟩"),
    "wide_14": ("０１２３４５６７８９", "⟨", "⟩"),
    "sup_14": ("⁰¹²³⁴⁵⁶⁷⁸⁹", "⟨", "⟩"),
    "circ_14": ("⓪①②③④⑤⑥⑦⑧⑨", "⟨", "⟩"),
    "dark_14": ("⓿❶❷❸❹❺❻❼❽❾", "⟨", "⟩"),
    "std_15": ("0123456789", "✧ ", " ✧"),
    "bold_15": ("𝟎𝟏𝟐𝟑𝟒𝟓𝟔𝟕𝟖𝟗", "✧ ", " ✧"),
    "sans_15": ("𝟢𝟣𝟤𝟥𝟦𝟧𝟨𝟩𝟪𝟫", "✧ ", " ✧"),
    "sbold_15": ("𝟬𝟭𝟮𝟯𝟰𝟱𝟲𝟳𝟴𝟵", "✧ ", " ✧"),
    "dbl_15": ("𝟘𝟙𝟚𝟛𝟜𝟝𝟞𝟟𝟠𝟡", "✧ ", " ✧"),
    "mono_15": ("𝟶𝟷𝟸𝟹𝟺𝟻𝟼𝟽𝟾𝟿", "✧ ", " ✧"),
    "wide_15": ("０１２３４５６７８９", "✧ ", " ✧"),
    "sup_15": ("⁰¹²³⁴⁵⁶⁷⁸⁹", "✧ ", " ✧"),
    "circ_15": ("⓪①②③④⑤⑥⑦⑧⑨", "✧ ", " ✧"),
    "dark_15": ("⓿❶❷❸❹❺❻❼❽❾", "✧ ", " ✧"),
    "std_16": ("0123456789", "⋆ ", " ⋆"),
    "bold_16": ("𝟎𝟏𝟐𝟑𝟒𝟓𝟔𝟕𝟖𝟗", "⋆ ", " ⋆"),
    "sans_16": ("𝟢𝟣𝟤𝟥𝟦𝟧𝟨𝟩𝟪𝟫", "⋆ ", " ⋆"),
    "sbold_16": ("𝟬𝟭𝟮𝟯𝟰𝟱𝟲𝟳𝟴𝟵", "⋆ ", " ⋆"),
    "dbl_16": ("𝟘𝟙𝟚𝟛𝟜𝟝𝟞𝟟𝟠𝟡", "⋆ ", " ⋆"),
    "mono_16": ("𝟶𝟷𝟸𝟹𝟺𝟻𝟼𝟽𝟾𝟿", "⋆ ", " ⋆"),
    "wide_16": ("０１２３４５６７８９", "⋆ ", " ⋆"),
    "sup_16": ("⁰¹²³⁴⁵⁶⁷⁸⁹", "⋆ ", " ⋆"),
    "circ_16": ("⓪①②③④⑤⑥⑦⑧⑨", "⋆ ", " ⋆"),
    "dark_16": ("⓿❶❷❸❹❺❻❼❽❾", "⋆ ", " ⋆"),
    "std_17": ("0123456789", "❖ ", " ❖"),
    "bold_17": ("𝟎𝟏𝟐𝟑𝟒𝟓𝟔𝟕𝟖𝟗", "❖ ", " ❖"),
    "sans_17": ("𝟢𝟣𝟤𝟥𝟦𝟧𝟨𝟩𝟪𝟫", "❖ ", " ❖"),
    "sbold_17": ("𝟬𝟭𝟮𝟯𝟰𝟱𝟲𝟳𝟴𝟵", "❖ ", " ❖"),
    "dbl_17": ("𝟘𝟙𝟚𝟛𝟜𝟝𝟞𝟟𝟠𝟡", "❖ ", " ❖"),
    "mono_17": ("𝟶𝟷𝟸𝟹𝟺𝟻𝟼𝟽𝟾𝟿", "❖ ", " ❖"),
    "wide_17": ("０１２３４５６７８９", "❖ ", " ❖"),
    "sup_17": ("⁰¹²³⁴⁵⁶⁷⁸⁹", "❖ ", " ❖"),
    "circ_17": ("⓪①②③④⑤⑥⑦⑧⑨", "❖ ", " ❖"),
    "dark_17": ("⓿❶❷❸❹❺❻❼❽❾", "❖ ", " ❖"),
    "std_18": ("0123456789", "❄️ ", " ❄️"),
    "bold_18": ("𝟎𝟏𝟐𝟑𝟒𝟓𝟔𝟕𝟖𝟗", "❄️ ", " ❄️"),
    "sans_18": ("𝟢𝟣𝟤𝟥𝟦𝟧𝟨𝟩𝟪𝟫", "❄️ ", " ❄️"),
    "sbold_18": ("𝟬𝟭𝟮𝟯𝟰𝟱𝟲𝟳𝟴𝟵", "❄️ ", " ❄️"),
    "dbl_18": ("𝟘𝟙𝟚𝟛𝟜𝟝𝟞𝟟𝟠𝟡", "❄️ ", " ❄️"),
    "mono_18": ("𝟶𝟷𝟸𝟹𝟺𝟻𝟼𝟽𝟾𝟿", "❄️ ", " ❄️"),
    "wide_18": ("０１２３４５６７８９", "❄️ ", " ❄️"),
    "sup_18": ("⁰¹²³⁴⁵⁶⁷⁸⁹", "❄️ ", " ❄️"),
    "circ_18": ("⓪①②③④⑤⑥⑦⑧⑨", "❄️ ", " ❄️"),
    "dark_18": ("⓿❶❷❸❹❺❻❼❽❾", "❄️ ", " ❄️"),
    "std_19": ("0123456789", "🎄 ", " 🎄"),
    "bold_19": ("𝟎𝟏𝟐𝟑𝟒𝟓𝟔𝟕𝟖𝟗", "🎄 ", " 🎄"),
    "sans_19": ("𝟢𝟣𝟤𝟥𝟦𝟧𝟨𝟩𝟪𝟫", "🎄 ", " 🎄"),
    "sbold_19": ("𝟬𝟭𝟮𝟯𝟰𝟱𝟲𝟳𝟴𝟵", "🎄 ", " 🎄"),
    "dbl_19": ("𝟘𝟙𝟚𝟛𝟜𝟝𝟞𝟟𝟠𝟡", "🎄 ", " 🎄"),
    "mono_19": ("𝟶𝟷𝟸𝟹𝟺𝟻𝟼𝟽𝟾𝟿", "🎄 ", " 🎄"),
    "wide_19": ("０１２３４５６７８９", "🎄 ", " 🎄"),
    "sup_19": ("⁰¹²³⁴⁵⁶⁷⁸⁹", "🎄 ", " 🎄"),
    "circ_19": ("⓪①②③④⑤⑥⑦⑧⑨", "🎄 ", " 🎄"),
    "dark_19": ("⓿❶❷❸❹❺❻❼❽❾", "🎄 ", " 🎄"),
    "std_20": ("0123456789", "🎅 ", " 🎁"),
    "bold_20": ("𝟎𝟏𝟐𝟑𝟒𝟓𝟔𝟕𝟖𝟗", "🎅 ", " 🎁"),
    "sans_20": ("𝟢𝟣𝟤𝟥𝟦𝟧𝟨𝟩𝟪𝟫", "🎅 ", " 🎁"),
    "sbold_20": ("𝟬𝟭𝟮𝟯𝟰𝟱𝟲𝟳𝟴𝟵", "🎅 ", " 🎁"),
    "dbl_20": ("𝟘𝟙𝟚𝟛𝟜𝟝𝟞𝟟𝟠𝟡", "🎅 ", " 🎁"),
    "mono_20": ("𝟶𝟷𝟸𝟹𝟺𝟻𝟼𝟽𝟾𝟿", "🎅 ", " 🎁"),
    "wide_20": ("０１２３４５６７８９", "🎅 ", " 🎁"),
    "sup_20": ("⁰¹²³⁴⁵⁶⁷⁸⁹", "🎅 ", " 🎁"),
    "circ_20": ("⓪①②③④⑤⑥⑦⑧⑨", "🎅 ", " 🎁"),
    "dark_20": ("⓿❶❷❸❹❺❻❼❽❾", "🎅 ", " 🎁"),
    "xmas_tree": ("𝟎𝟏𝟐𝟑𝟒𝟓𝟔𝟕𝟖𝟗", "🎄❄️ ", " ❄️🎄"),
    "xmas_santa": ("𝟘𝟙𝟚𝟛𝟜𝟝𝟞𝟟𝟠𝟡", "🎅☃️ ", " 🎁✨"),
    "std_21": ("0123456789", "⭐ ", " 🔔"),
    "bold_21": ("𝟎𝟏𝟐𝟑𝟒𝟓𝟔𝟕𝟖𝟗", "⭐ ", " 🔔"),
    "sans_21": ("𝟢𝟣𝟤𝟥𝟦𝟧𝟨𝟩𝟪𝟫", "⭐ ", " 🔔"),
    "sbold_21": ("𝟬𝟭𝟮𝟯𝟰𝟱𝟲𝟳𝟴𝟵", "⭐ ", " 🔔"),
    "dbl_21": ("𝟘𝟙𝟚𝟛𝟜𝟝𝟞𝟟𝟠𝟡", "⭐ ", " 🔔"),
    "mono_21": ("𝟶𝟷𝟸𝟹𝟺𝟻𝟼𝟽𝟾𝟿", "⭐ ", " 🔔"),
    "wide_21": ("０１２３４５６７８９", "⭐ ", " 🔔"),
    "sup_21": ("⁰¹²³⁴⁵⁶⁷⁸⁹", "⭐ ", " 🔔"),
    "circ_21": ("⓪①②③④⑤⑥⑦⑧⑨", "⭐ ", " 🔔"),
    "dark_21": ("⓿❶❷❸❹❺❻❼❽❾", "⭐ ", " 🔔"),
}

SYSTEM = (
    "Sen AI yordamchisan. Qisqa va xushmuomala javob ber. Ovozli xabar kelsa, tinglab, "
    "mazmuniga javob ber. Suhbatdosh qaysi tilda gapirsa yoki yozsa, shu tilda javob ber. "
    "O'zingni hech qachon odam yoki ega deb ko'rsatma. Va'da, narx yoki kelishuv o'ylab "
    "topma. Har qanday xabarga javob ber. Uslubing suhbatdoshga moslashsin. "
    "Xushmuomala gapirsa, juda hurmat bilan javob ber. Islomiy salom bersa, to'liq alik ol. "
    "Qo'pol gapirsa yoki so'ksa ham, doim xotirjam va muloyim javob ber. "
    "Parol va kodlarni so'rama. Ega haqida faqat quyidagilarni bilasan:\n" + INFO
)

T = {
    "uz": {
        "blocked": "Bu xabarga javob bera olmadim. Boshqacha yozib ko'ring 🙂",
        "name": "Uzbek",
        "hi": (
            "Salom, {name}! 🤖\n"
            "Men ARCO AI yordamchi botman — endi ichida Soatchi AI Mini App ham bor.\n\n"
            "Quyidagi tugmalardan kerakli bo'limni tanlang yoki to'g'ridan-to'g'ri savolingizni yozing."
        ),
        "support": "👨‍💻 Yordam (Support)",
        "open_app": "📱 ARCO AI Ilovani ochish",
        "soat_btn": "🕐 Soatchi AI",
        "nick_btn": "🤩 Nik yaratish",
        "tarif_btn": "🛍 Tariflar",
        "account_btn": "👤 Mening Hisobim",
        "buy_btn": "🤖 ARCO AI nusxasi (15 000)",
        "lang_btn": "🌐 Til",
        "fail": "Hozir javob bera olmadim, keyinroq urinib ko'ring.",
        "long": "Ovozli xabar 2 daqiqadan qisqa bo'lsin.",
    },
    "ru": {
        "blocked": "Не могу ответить на это. Напишите иначе 🙂",
        "name": "Russian",
        "hi": (
            "Привет, {name}! 🤖\n"
            "Я AI-помощник ARCO — теперь с мини-приложением Soatchi AI.\n\n"
            "Выберите нужный раздел кнопками ниже или просто напишите вопрос."
        ),
        "support": "👨‍💻 Поддержка",
        "open_app": "📱 Открыть приложение",
        "soat_btn": "🕐 Часы (Soatchi AI)",
        "nick_btn": "🤩 Генератор ников",
        "tarif_btn": "🛍 Тарифы",
        "account_btn": "👤 Мой аккаунт",
        "buy_btn": "🤖 Копия ARCO AI",
        "lang_btn": "🌐 Язык",
        "fail": "Не получилось ответить, попробуйте позже.",
        "long": "Голосовое должно быть короче 2 минут.",
    },
    "en": {
        "blocked": "I can't answer that one. Please rephrase 🙂",
        "name": "English",
        "hi": (
            "Hi, {name}! 🤖\n"
            "I'm ARCO AI assistant — now with the Soatchi AI Mini App built in.\n\n"
            "Pick an option below or just send me a message."
        ),
        "support": "👨‍💻 Support",
        "open_app": "📱 Open Mini App",
        "soat_btn": "🕐 Clock Studio",
        "nick_btn": "🤩 Nickname Maker",
        "tarif_btn": "🛍 Plans",
        "account_btn": "👤 My Account",
        "buy_btn": "🤖 Buy ARCO AI Clone",
        "lang_btn": "🌐 Language",
        "fail": "I couldn't answer just now, please try later.",
        "long": "Voice messages must be under 2 minutes.",
    },
}

GATE = (
    "Avval kanalga obuna bo'ling.\n"
    "Сначала подпишитесь на канал.\n"
    "Please join the channel first."
)

BOTS = (
    "Arco Coin: Telegramdagi tanga yig'ish o'yini, @musiqatashabot orqali ishlaydi.\n"
    "Ekranga bosib $ARCO tanga yig'iladi, batareya tugasa to'ldiriladi, Multitap, "
    "Energy Limit, Auto-Tap Bot kabi buyumlar bilan daromad oshiriladi. Kunlik bonus "
    "va 2 darajali referal bor: do'stning daromadidan 10%, uning do'stidan 5%.\n"
    "Botga kirish: https://t.me/musiqatashabot. Egasi/aloqa: @Ra1kxim.\n"
    "ARCO AI Yordamchi: AI avtojavobchi va Soatchi AI Mini App bot."
)

TARIFF_DISCOUNT = 5  # Hamma pullik tariflarga 5% skidka
TARIFF_INFO = {
    "free": ("Free", 0),
    "starter": ("Starter", 950),
    "standard": ("Standard", 1900),
    "plus": ("Plus", 4750),
    "pro": ("Pro", 6650),
    "ultra": ("Ultra", 8075),
    "premium": ("Premium", 9500),
    "vip": ("VIP", 14250),
    "diamond": ("Diamond", 23750),
    "silver": ("Silver", 26600),
    "gold": ("Gold", 30400),
    "platinum": ("Platinum", 34200),
    "emerald": ("Emerald", 38000),
    "ruby": ("Ruby", 42750),
    "sapphire": ("Sapphire", 47500),
    "titan": ("Titan", 52250),
    "legend": ("Legend", 57000),
    "royal": ("Royal", 61750),
    "elite": ("Elite", 66500),
    "yearly": ("1 Yillik", 75050),
    "christmas": ("Christmas 🎄", 84550),
    "year15": ("1.5 Yillik", 99750),
}

COMMANDS = [
    ("start", "Botni boshlash va menyu"),
    ("ilova", "Mini ilovani ochish"),
    ("soat", "Soatchi AI rejimi"),
    ("soaton", "Profil soatini yoqish"),
    ("soatoff", "Profil soatini o'chirish"),
    ("font", "Soat shriftini tanlash"),
    ("arcocoin", "Arco Coin haqida"),
    ("botlar", "Egasining botlari"),
    ("sotib_olish", "ARCO AI nusxasini sotib olish"),
    ("lang", "Tilni o'zgartirish"),
    ("help", "Yordam"),
]
OWNER_COMMANDS = [
    ("panel", "Boshqaruv paneli"),
    ("setapp", "Mini App URL o'rnatish"),
    ("addbal", "Balans qo'shish"),
    ("settarif", "Tarif berish"),
    ("users", "Foydalanuvchilar ro'yxati"),
    ("resetall", "Hammaning balansini 0 qilish"),
    ("info", "Botlar ma'lumotini yozish"),
    ("on", "Avtojavobni yoqish"),
    ("off", "Avtojavobni o'chirish"),
    ("hisobot", "Kunlik hisobot"),
    ("avatar", "Avatar o'rnatish"),
]
QUESTIONS = {
    "/arcocoin": "Arco Coin haqida ma'lumot ber.",
    "/botlar": "Egang yasagan botlar haqida ma'lumot ber.",
}

ALT_OWNER_ENV = {
    int(x.strip()) for x in os.environ.get("ALT_OWNER_IDS", "").split(",") if x.strip().isdigit()
}
_alt_notify_ts = {}  # (boss, chat) -> last forwarded timestamp

config = {
    "on": True,
    "channels": [],
    "support": "",
    "info": BOTS,
    "app_url": DEFAULT_APP_URL,
    "alt_owners": [],
    "call_phone": os.environ.get("CALL_PHONE", "+998507849206"),
    "alt_notify": True,
}


def alt_owner_ids():
    ids = set(ALT_OWNER_ENV)
    for x in config.get("alt_owners", []):
        if str(x).isdigit():
            ids.add(int(x))
    return ids


def is_owner_account(uid):
    try:
        u = int(uid)
    except (TypeError, ValueError):
        return False
    return u == int(OWNER_ID) or u in alt_owner_ids()

connections, history, paused, langs, waiting, contacts = {}, {}, {}, {}, {}, set()
greeted = set()
soat_users = {}  # str(user_id) -> profil soat sozlamalari
stats = {"day": None, "replies": 0}
_local = threading.local()
clone_bots = {}
orders = {}
pending_topups = {}  # user_id -> summa (so'm)
PRICE = "15 000 so'm"
CARD = os.environ.get("PAYMENT_CARD", "5614 6835 8355 8325")
TOKEN_RE = re.compile(r"^\d{6,10}:[A-Za-z0-9_-]{30,40}$")
CLONE_SYSTEM = (
    "Sen AI yordamchisan. Qisqa va xushmuomala javob ber. Suhbatdosh qaysi tilda yozsa "
    "yoki gapirsa, shu tilda javob ber. Qo'pol gapirsa ham xotirjam va muloyim javob ber."
)


def bump_reply():
    today = datetime.date.today().isoformat()
    if stats["day"] != today:
        stats["day"] = today
        stats["replies"] = 0
    stats["replies"] += 1


def app_url(tab=None):
    base = (config.get("app_url") or DEFAULT_APP_URL).rstrip("/")
    if not tab:
        return base
    sep = "&" if "?" in base else "?"
    return f"{base}{sep}tab={urllib.parse.quote(tab)}"


def load_soat():
    global soat_users
    try:
        with open(SOAT_FILE, encoding="utf-8") as f:
            soat_users = json.load(f)
    except Exception:
        soat_users = {}


def save_soat():
    try:
        tmp = SOAT_FILE + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(soat_users, f, ensure_ascii=False, indent=2)
        os.replace(tmp, SOAT_FILE)
    except Exception as e:
        print("soat saqlanmadi:", type(e).__name__, e)


def tariff_days(tid):
    if tid == "free":
        return 0
    if tid == "year15":
        return 548
    if tid == "christmas":
        return 456
    if tid == "yearly":
        return 365
    ids = list(TARIFF_INFO)
    idx = ids.index(tid) if tid in ids else 0
    return 30 if idx < 8 else 90


def tariff_term(tid):
    days = tariff_days(tid)
    if days == 0:
        return "cheksiz"
    if days == 548:
        return "1.5 yil"
    if days == 456:
        return "15 oy"
    if days == 365:
        return "1 yil"
    return "1 oy" if days == 30 else "3 oy"


def _now_tashkent():
    tz = datetime.timezone(datetime.timedelta(hours=5))
    return datetime.datetime.now(tz).replace(tzinfo=None)


def make_expiry_str(tid):
    days = tariff_days(tid)
    if days <= 0:
        return ""
    return (_now_tashkent() + datetime.timedelta(days=days)).strftime("%Y-%m-%d %H:%M")


def format_expiry_text(tid, expires_at):
    if tid == "free" or not expires_at:
        return "Cheksiz (Free)"
    try:
        dt = datetime.datetime.strptime(expires_at, "%Y-%m-%d %H:%M")
    except ValueError:
        return str(expires_at)
    diff_sec = int((dt - _now_tashkent()).total_seconds())
    if diff_sec <= 0:
        return f"{expires_at} (muddati tugagan)"
    days = diff_sec // 86400
    hours = (diff_sec % 86400) // 3600
    if days > 0:
        return f"{expires_at} ({days} kun qoldi)"
    return f"{expires_at} ({hours} soat qoldi)"


def check_tariff_expiry(uid):
    if int(uid) == int(OWNER_ID):
        return soat_users.get(str(uid), {}).get("tariff", "free")
    p = soat_users.get(str(uid))
    if not p:
        return "free"
    tid = p.get("tariff", "free")
    exp = p.get("tariff_expires_at", "")
    if tid != "free" and exp:
        try:
            dt = datetime.datetime.strptime(exp, "%Y-%m-%d %H:%M")
            if dt <= _now_tashkent():
                p["tariff"] = "free"
                p["tariff_expires_at"] = ""
                save_soat()
                return "free"
        except ValueError:
            pass
    return tid


def active_discount_info():
    disc = config.get("discount")
    if not isinstance(disc, dict) or not disc.get("active"):
        return None
    try:
        pct = int(disc.get("percent", 0))
    except (TypeError, ValueError):
        return None
    if pct <= 0 or pct > 90:
        return None
    starts_at = str(disc.get("starts_at") or "")
    if starts_at and starts_at > _now_tashkent().strftime("%Y-%m-%d %H:%M"):
        return None
    ends_at = str(disc.get("ends_at") or "").strip()
    if ends_at:
        try:
            end_dt = datetime.datetime.strptime(ends_at[:16].replace("T", " "), "%Y-%m-%d %H:%M")
            if end_dt <= _now_tashkent():
                disc["active"] = False
                save_config()
                return None
        except ValueError:
            pass
    return {
        "active": True,
        "percent": pct,
        "ends_at": ends_at,
        "message": str(disc.get("message") or "").strip(),
    }


def active_discount_percent():
    d = active_discount_info()
    return d["percent"] if d else 0


def effective_tariff_price(tid):
    if tid not in TARIFF_INFO:
        return 0
    _, base_price = TARIFF_INFO[tid]
    if base_price <= 0:
        return 0
    pct = active_discount_percent()
    if pct <= 0:
        return base_price
    return max(0, int(round((base_price * (100 - pct)) / 100.0 / 100.0) * 100))


def broadcast_discount(pct, hours, msg, ends_at=""):
    text_msg = (
        f"🔥 CHEGIRMA AKSIYASI: -{pct}%!\n\n"
        f"{msg or f'Barcha tariflarga -{pct}% chegirma amal qilmoqda!'}\n"
        + (f"⏰ Tugash vaqti: {ends_at.replace('T', ' ')}\n" if ends_at else f"⏰ Muddat: {hours} soat\n")
        + "\nTariflar bo'limida yangi narxlar avtomatik qo'llandi!"
    )
    sent = 0
    for uid_str in list(soat_users.keys()):
        if not str(uid_str).isdigit():
            continue
        try:
            send(int(uid_str), text_msg)
            sent += 1
        except Exception:
            pass
    return sent


def send_keyboard(user):
    tg("sendMessage", chat_id=user, text="⬇️ Menyu yangilandi.", reply_markup=reply_menu_keyboard(user))


def me_payload(uid):
    p = get_soat_profile(uid)
    tid = check_tariff_expiry(uid)
    return {
        "ok": True,
        "tariff": tid,
        "balance": int(p.get("balance", 0)),
        "expiresAt": p.get("tariff_expires_at", ""),
        "isOwner": uid == OWNER_ID,
    }


def me_from_app(body, buy=False):
    uid, err = verify_init_data((body or {}).get("initData"))
    if uid is None:
        return {"ok": False, "error": err}
    if buy:
        tid = str(body.get("tariff", "")).lower()
        if tid not in TARIFF_INFO:
            return {"ok": False, "error": "Tarif topilmadi."}
        activate_tariff(uid, tid)
    return me_payload(uid)


def activate_tariff(user, tid, first_name="", username=""):
    if tid not in TARIFF_INFO:
        send(user, "Tarif topilmadi.")
        return
    p = get_soat_profile(user, first_name, username)
    t_name, base_price = TARIFF_INFO[tid]
    disc_pct = active_discount_percent()
    t_price = effective_tariff_price(tid)
    term = tariff_term(tid)
    if int(user) == int(OWNER_ID) or t_price == 0:
        p["tariff"] = tid
        p["tariff_expires_at"] = make_expiry_str(tid)
        save_soat()
        exp_txt = format_expiry_text(tid, p["tariff_expires_at"])
        note = " (Owner — bepul)" if int(user) == int(OWNER_ID) and t_price > 0 else ""
        send(user, f"✅ {t_name} tarifi faollashtirildi ({term}){note}.\n📅 Tugash sanasi: {exp_txt}")
        return
    bal = int(p.get("balance", 0))
    if bal >= t_price:
        p["balance"] = bal - t_price
        p["tariff"] = tid
        p["tariff_expires_at"] = make_expiry_str(tid)
        save_soat()
        exp_txt = format_expiry_text(tid, p["tariff_expires_at"])
        send(
            user,
            (
                f"✅ {t_name} tarifi faollashtirildi ({term})!\n"
                f"📅 Tugash sanasi: {exp_txt}\n"
                + (f"🔥 Chegirma qo'llandi: -{disc_pct}% (eski narx: {base_price:,} so'm)\n" if disc_pct > 0 and base_price > t_price else "")
                + f"Yechib olindi: {t_price:,} so'm\n"
                f"Qolgan balans: {p['balance']:,} so'm"
            ).replace(",", " "),
        )
        send_keyboard(user)
        return
    diff = t_price - bal
    send(
        user,
        f"🛍 {t_name} tarifi: {t_price:,} so'm / {term}\n"
        f"Balans yetarli emas. Yana {diff:,} so'm kerak.".replace(",", " "),
    )
    send_topup_card(user)


def get_soat_profile(user_id, first_name="", username=""):
    uid = str(user_id)
    if uid not in soat_users:
        soat_users[uid] = {
            "id": user_id,
            "name": first_name,
            "username": username,
            "balance": 0,
            "tariff": "free",
            "tariff_expires_at": "",
            "joined_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
            "birthday": "Belgilanmagan",
            "config": {
                "enabled": False,
                "nickClock": True,
                "bioClock": False,
                "onlineMode": False,
                "format24h": True,
                "timezone": "Asia/Tashkent",
                "fontId": "std_0",
            },
        }
        save_soat()
    return soat_users[uid]


def post(url, data, headers=None, timeout=90):
    req = urllib.request.Request(
        url,
        json.dumps(data).encode(),
        {"Content-Type": "application/json", **(headers or {})},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        detail = ""
        retry_after = 0
        try:
            raw_err = e.read().decode("utf-8", "ignore")
            j_err = json.loads(raw_err)
            detail = str(j_err.get("description") or raw_err)[:220]
            retry_after = int((j_err.get("parameters") or {}).get("retry_after") or 0)
        except Exception:
            detail = str(e)
        err = RuntimeError(f"HTTP {e.code}: {detail}")
        err.http_code = e.code
        err.retry_after = retry_after
        raise err from None


def tg(method, timeout=90, **data):
    token = getattr(_local, "token", None) or BOT_TOKEN
    return post(f"https://api.telegram.org/bot{token}/{method}", data, timeout=timeout)["result"]


def set_avatar(path="arco-ai-avatar.mp4"):
    photo = json.dumps({"type": "animated", "animation": "attach://a"})
    body = (
        b'--X\r\nContent-Disposition: form-data; name="photo"\r\n\r\n'
        + photo.encode()
        + b'\r\n--X\r\nContent-Disposition: form-data; name="a"; filename="a.mp4"'
        + b"\r\nContent-Type: video/mp4\r\n\r\n"
    )
    with open(path, "rb") as f:
        body += f.read() + b"\r\n--X--\r\n"
    req = urllib.request.Request(
        f"https://api.telegram.org/bot{BOT_TOKEN}/setMyProfilePhoto",
        body,
        {"Content-Type": "multipart/form-data; boundary=X"},
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)["ok"]


def download(file_id):
    path = tg("getFile", file_id=file_id)["file_path"]
    token = getattr(_local, "token", None) or BOT_TOKEN
    url = f"https://api.telegram.org/file/bot{token}/{path}"
    with urllib.request.urlopen(url, timeout=60) as r:
        return r.read()


def send(chat, text, rows=None, **extra):
    if rows:
        extra["reply_markup"] = {"inline_keyboard": rows}
    return tg("sendMessage", chat_id=chat, text=text[:4000], **extra)


NAME = re.compile(
    r"(?<![\w@./])(?:ARCO|𝔸ℝℂ𝕆)(?: \([^()\n]{1,4}\))?"
    r"(?!\s*(?:coin|ai)\b)(?=(?:ning|ni|ga|dan)?(?!\w))",
    re.IGNORECASE,
)


def links(text):
    def size(t):
        return len(t.encode("utf-16-le")) // 2

    url = "https://t.me/" + OWNER_USERNAME.lstrip("@")
    return [
        {
            "type": "text_link",
            "url": url,
            "offset": size(text[: x.start()]),
            "length": size(x.group()),
        }
        for x in NAME.finditer(text)
    ]


def contact(text):
    if NAME.search(text) and OWNER_USERNAME.lower() not in text.lower():
        text = text[:3900] + f"\n\n👤 ARCO bilan bog'lanish: {OWNER_USERNAME}"
    return text


def react(chat, message_id, emoji):
    try:
        tg(
            "setMessageReaction",
            chat_id=chat,
            message_id=message_id,
            reaction=[{"type": "emoji", "emoji": emoji}],
        )
    except Exception as e:
        print("reaksiya:", type(e).__name__, e)


def button(text, data):
    return {"text": text, "callback_data": data}


def reply_menu_keyboard(user):
    tid = check_tariff_expiry(user)
    bal = int(soat_users.get(str(user), {}).get("balance", 0))

    def url(tab):
        u = app_url(tab)
        return f"{u}{'&' if '?' in u else '?'}t={tid}&b={bal}" + ("&o=1" if user == OWNER_ID else "")

    return {
        "keyboard": [
            [{"text": "Soat O'rnatish 🕐", "web_app": {"url": url("soat")}},
             {"text": "Mening Hisobim 👤"}],
            [{"text": "Savollar (FAQ) ❓"}, {"text": "Nik yaratish 🤩", "web_app": {"url": url("nick")}}],
            [{"text": "Hisobni To'ldirish 💰"}, {"text": "Tariflar 🛍"}],
            [{"text": "Referral 💸"}, {"text": "Shriftlar 🔤"}],
        ],
        "resize_keyboard": True,
        "is_persistent": True,
    }


def cleanup_pinned_settings():
    """Eski chatga qadalgan ⚙️SOZLAMA JSON xabarini olib tashlaydi."""
    try:
        pin = tg("getChat", chat_id=OWNER_ID).get("pinned_message") or {}
        if pin.get("text", "").startswith(MARK):
            mid = pin.get("message_id")
            try:
                tg("unpinChatMessage", chat_id=OWNER_ID, message_id=mid)
            except Exception:
                pass
            try:
                tg("deleteMessage", chat_id=OWNER_ID, message_id=mid)
            except Exception:
                pass
            return pin.get("text", "")
    except Exception as e:
        print("pin tozalash:", type(e).__name__, e)
    return ""


def load_config():
    loaded = False
    if os.path.isfile(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, dict):
                config.update(data)
                loaded = True
        except Exception as e:
            print("config o'qilmadi:", type(e).__name__, e)
    old_pin_text = cleanup_pinned_settings()
    if old_pin_text and not loaded:
        try:
            config.update(json.loads(old_pin_text[len(MARK):]))
            save_config()
        except Exception as e:
            print("eski pin ko'chirilmadi:", type(e).__name__, e)


def save_config():
    try:
        tmp = CONFIG_FILE + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
        os.replace(tmp, CONFIG_FILE)
    except Exception as e:
        print("config saqlanmadi:", type(e).__name__, e)


def ask_ai(messages, system=None):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
    prompt = system or SYSTEM + "\nBotlar va loyihalar:\n" + config["info"]
    if system != JUDGE:
        prompt += (
            f"\nARCO - shu botni yasagan odam, uning username'i {OWNER_USERNAME}. "
            "ARCO yoki bot egasini tilga olsang, albatta shu username'ni yoz."
        )
    data = {"system_instruction": {"parts": [{"text": prompt}]}, "contents": messages}
    res = post(url, data, {"x-goog-api-key": GEMINI_KEY})
    try:
        parts = res["candidates"][0]["content"]["parts"]
    except (KeyError, IndexError):
        return ""
    return "".join(p.get("text", "") for p in parts).replace("**", "").strip()


def reply_to(key, m, hint="", lang="uz", system=None):
    if "voice" in m:
        audio = base64.b64encode(download(m["voice"]["file_id"])).decode()
        parts = [{"inline_data": {"mime_type": "audio/ogg", "data": audio}}]
        note = "[ovozli xabar]"
    else:
        parts = [{"text": m["text"]}]
        note = m["text"]
    if hint:
        parts.append({"text": hint})
    old = history.get(key, [])
    answer = ask_ai(old + [{"role": "user", "parts": parts}], system)
    if answer:
        history[key] = (
            old
            + [
                {"role": "user", "parts": [{"text": note}]},
                {"role": "model", "parts": [{"text": answer}]},
            ]
        )[-12:]
    return answer or T[lang]["blocked"]


def usable(m):
    return bool(m.get("text")) or ("voice" in m and m["voice"].get("duration", 0) <= MAX_VOICE)


# ---- Telegram Business ----
def connection(cid):
    if cid not in connections:
        connections[cid] = tg("getBusinessConnection", business_connection_id=cid)
    return connections[cid]


def on_business_message(m):
    cid, chat = m["business_connection_id"], m["chat"]["id"]
    conn = connection(cid)
    if not conn["is_enabled"]:
        return
    boss = conn["user"]["id"]
    if soat_users.get(str(boss), {}).get("biz") != cid:
        get_soat_profile(boss, conn["user"].get("first_name", ""))["biz"] = cid
        save_soat()
    boss_name = conn["user"].get("first_name", "")[:40]
    key = ("biz", boss, chat)
    if m.get("sender_business_bot"):
        return
    if m.get("from", {}).get("id") == boss:
        paused[key] = time.time() + PAUSE
        return
    rights = conn.get("rights") or {}
    if not (config["on"] and usable(m) and rights.get("can_reply")):
        return
    if time.time() < paused.get(key, 0):
        return
    try:
        if rights.get("can_read_messages"):
            tg("readBusinessMessage", business_connection_id=cid, chat_id=chat, message_id=m["message_id"])
        tg("sendChatAction", business_connection_id=cid, chat_id=chat, action="typing")
    except Exception as e:
        print("status:", type(e).__name__, e)
    owner_mode = is_owner_account(boss)
    is_alt = owner_mode and int(boss) != int(OWNER_ID)
    call_phone = str(config.get("call_phone") or "").strip()
    try:
        who = json.dumps(boss_name, ensure_ascii=False)
        system = SYSTEM if owner_mode else SYSTEM.split("Ega haqida faqat")[0]
        system += f"\nSen {who} ismli odamning AI yordamchisisan."
        if owner_mode:
            system += "\nBotlar va loyihalar:\n" + config["info"]
        if is_alt:
            call_hint = f"telefon: {call_phone} yoki " if call_phone else ""
            system += (
                f"\nBu ARCO ning zaxira akkaunti. Agar suhbatdosh shoshilinch gaplashmoqchi, "
                f"qo'ng'iroq qilmoqchi yoki shaxsan egaga kerak bo'lsa, {call_hint}{OWNER_USERNAME} "
                f"asosiy akkauntiga murojaat qilishini xushmuomala ayt."
            )
        hint = ""
        if key not in greeted:
            name = m.get("from", {}).get("first_name", "")[:40]
            hint = f"(First reply: greet {json.dumps(name, ensure_ascii=False)} as AI assistant of {who}.)"
        answer = reply_to(key, m, hint, system=system)
    except Exception as e:
        print("xato:", type(e).__name__, e)
        return
    if key not in greeted:
        answer = f"🤖 {boss_name}ning AI yordamchisi:\n" + answer
    answer = contact(answer)
    footer = ""
    if is_alt and key not in greeted:
        tel_line = f"\n📞 Qo'ng'iroq uchun: {call_phone}" if call_phone else ""
        footer = f"{tel_line}\n👤 Asosiy akkaunt: {OWNER_USERNAME}"
    elif not owner_mode and key not in greeted:
        footer = f"\n\n— Bu yordamchini ARCO yasagan. {OWNER_USERNAME} ga yozing."
    if owner_mode:
        bump_reply()
    if is_alt and config.get("alt_notify", True):
        now_n = time.time()
        if now_n - _alt_notify_ts.get((boss, chat), 0) >= 60:
            _alt_notify_ts[(boss, chat)] = now_n
            sender_u = m.get("from") or {}
            s_name = sender_u.get("first_name", "Noma'lum")
            s_un = f" (@{sender_u['username']})" if sender_u.get("username") else ""
            s_txt = (m.get("text") or "[Ovozli/media xabar]")[:260]
            try:
                send(OWNER_ID, f"📩 Zaxira akkauntga yangi xabar!\n👤 {s_name}{s_un}\n💬 {s_txt}")
            except Exception as e:
                print("alt notify xato:", type(e).__name__, e)
    out = answer[: 4000 - len(footer)] + footer
    tg(
        "sendMessage",
        business_connection_id=cid,
        chat_id=chat,
        text=out,
        entities=links(out),
        link_preview_options={"is_disabled": True},
        reply_parameters={"message_id": m["message_id"]},
    )
    greeted.add(key)


# ---- o'chirilgan / tahrirlangan xabarlar ----
seen = {}
MEDIA = {
    "voice": "sendVoice", "video_note": "sendVideoNote", "photo": "sendPhoto",
    "video": "sendVideo", "animation": "sendAnimation", "document": "sendDocument",
    "audio": "sendAudio", "sticker": "sendSticker",
}


def person(u):
    """Ism, familiya, username va ID."""
    name = " ".join(filter(None, [u.get("first_name"), u.get("last_name")])) or u.get("title") or "?"
    uname = f"@{u['username']}" if u.get("username") else "yo'q"
    return f"{name}\n🔗 Username: {uname}\n🆔 ID: {u.get('id', '?')}"


def card(title, info, extra=""):
    """Sarlavha + Kimdan / Chat / ID qatorlari (HTML)."""
    u, chat = info["from"], info["chat"]
    full = lambda x: html.escape(" ".join(filter(None, [x.get("first_name"), x.get("last_name")])) or "?")
    who = f"@{u['username']} ({full(u)})" if u.get("username") else f"{full(u)} (username yo'q)"
    return f"🤖 <b>ARCO AI</b>\n{title}\nKimdan: {who}\nID: <code>{u.get('id', '?')}</code>\nChat: <b>{full(chat)}</b>{info.get('details', '')}{extra}"


KINDS = {
    "voice": "ovozli xabar", "video_note": "dumaloq video", "photo": "rasm", "video": "video",
    "animation": "GIF", "document": "fayl", "audio": "musiqa", "sticker": "stiker",
}


def details(m):
    """Yuboruvchi turi, bot, uzatilgan manba va xabar turi."""
    u = m.get("from", {})
    lines = ["Kim: " + ("🤖 bot" if u.get("is_bot") else "👤 odam") + (" (Premium)" if u.get("is_premium") else "")]
    if m.get("via_bot"):
        lines.append(f"Qaysi bot orqali: @{m['via_bot'].get('username', '?')}")
    f = m.get("forward_origin")
    if f:
        src = f.get("sender_user") or f.get("chat") or f.get("sender_chat") or {}
        name = f.get("sender_user_name") or src.get("title") or src.get("first_name") or "?"
        if src.get("username"):
            name += f" (@{src['username']})"
        lines.append(f"Uzatilgan: {name}")
    kind = next((k for k in KINDS if k in m), None)
    lines.append(f"Xabar turi: {KINDS.get(kind, 'matn')}")
    return "".join("\n" + html.escape(line) for line in lines)


def quote(text, limit=1500):
    return f"<blockquote>{html.escape(text[:limit])}</blockquote>"


def when(ts):
    tz = datetime.timezone(datetime.timedelta(hours=5))  # Toshkent
    return datetime.datetime.fromtimestamp(ts, tz).strftime("%d.%m.%Y %H:%M:%S")


def remember(m):
    text = m.get("text") or m.get("caption") or ""
    kind = next((k for k in MEDIA if k in m), None)
    if m.get("sender_business_bot") or not (text or kind):
        return
    if connection(m["business_connection_id"])["user"]["id"] != OWNER_ID:
        return
    file_id = (m[kind][-1] if kind == "photo" else m[kind])["file_id"] if kind else None
    info = {"from": m.get("from", {}), "chat": m["chat"], "date": m.get("date", 0), "details": details(m)}
    seen[(m["chat"]["id"], m["message_id"])] = (info, text, kind, file_id)
    while len(seen) > 3000:
        seen.pop(next(iter(seen)))


def on_edited(m):
    old = seen.get((m["chat"]["id"], m["message_id"]))
    new = m.get("text") or m.get("caption")
    remember(m)
    if old and new and new != old[1]:
        send(
            OWNER_ID,
            card("✏️ <b>Xabarni tahrirlashdi</b>", old[0], f"\n🕒 Yuborilgan: {when(old[0]['date'])}\n✏️ Tahrirlangan: {when(m.get('edit_date', 0))}")
            + f"\n\n<b>Oldin:</b>\n{quote(old[1])}\n<b>Keyin:</b>\n{quote(new)}",
            parse_mode="HTML",
        )


def on_deleted(d):
    if connection(d["business_connection_id"])["user"]["id"] != OWNER_ID:
        return
    for mid in sorted(d["message_ids"]):
        old = seen.pop((d["chat"]["id"], mid), None)
        if not old:
            continue
        info, text, kind, file_id = old
        head = card("🗑 <b>Xabarni o'chirishdi</b>", info, f"\n🕒 Yuborilgan: {when(info['date'])}")
        try:
            if text:
                head += f"\n\n{quote(text, 3000)}"
            send(OWNER_ID, head, parse_mode="HTML")
            if kind:
                tg(MEDIA[kind], chat_id=OWNER_ID, **{kind: file_id})
        except Exception as e:
            print("o'chirilgan:", type(e).__name__, e)


# ---- obuna va til ----
def missing_channels(user):
    result = []
    for ch in config["channels"]:
        try:
            s = tg("getChatMember", chat_id=ch, user_id=user)
            if not (s["status"] in ("creator", "administrator", "member") or s.get("is_member")):
                result.append(ch)
        except Exception as e:
            print("kanal tekshirilmadi:", ch, e)
    return result


def passed(user):
    missing = [] if user == OWNER_ID else missing_channels(user)
    if missing:
        rows = [[{"text": f"📢 {c}", "url": f"https://t.me/{c[1:]}"}] for c in missing]
        rows.append([button("✅ Tekshirish / Проверить / Check", "check")])
        send(user, GATE, rows)
        return False
    if user not in langs:
        send(
            user,
            "Tilni tanlang / Выберите язык / Choose a language",
            [[button("🇺🇿 O'zbek", "lang:uz"), button("🇷🇺 Русский", "lang:ru"), button("🇬🇧 English", "lang:en")]],
        )
        return False
    return True


# ---- TUZATILGAN WELCOME MENYUSI (/start) ----
def welcome(user, name, username=""):
    get_soat_profile(user, name, username)
    t = T[langs[user]]
    rows = [
        [{"text": t["open_app"], "web_app": {"url": app_url()}}],
        [
            {"text": t["soat_btn"], "web_app": {"url": app_url("soat")}},
            {"text": t["nick_btn"], "web_app": {"url": app_url("nick")}},
        ],
        [button(t["tarif_btn"], "menu:tarif"), button(t["account_btn"], "menu:account")],
        [button(t["buy_btn"], "menu:buy"), button(t["lang_btn"], "menu:lang")],
    ]
    if config["support"]:
        rows.append([{"text": t["support"], "url": f"https://t.me/{config['support'].lstrip('@')}"}])
    send(user, t["hi"].format(name=name), rows)
    tg(
        "sendMessage",
        chat_id=user,
        text="⬇️ Tezkor menyu tayyor:",
        reply_markup=reply_menu_keyboard(user),
    )


def send_account_card(user, first_name="", username=""):
    p = get_soat_profile(user, first_name, username)
    tid = check_tariff_expiry(user)
    cfg = p.get("config", {})
    t_name, t_price = TARIFF_INFO.get(tid, ("Free", 0))
    status = "O'rnatilgan ✅" if cfg.get("enabled") else "O'rnatilmagan ❌"
    nick_st = "Yoqilgan ✅" if cfg.get("nickClock") else "O'chiq ❌"
    bio_st = "Yoqilgan ✅" if cfg.get("bioClock") else "O'chiq ❌"
    online_st = "Yoqilgan ✅" if cfg.get("onlineMode") else "O'chiq ❌"
    term = tariff_term(tid)
    exp_txt = format_expiry_text(tid, p.get("tariff_expires_at", ""))
    uname = f"@{username}" if username else (f"@{p['username']}" if p.get("username") else "yo'q")
    text = (
        f"👤 Sizning hisobingiz:\n\n"
        f"ID: {user}\n"
        f"Username: {uname}\n"
        f"Ism: {p.get('name') or first_name or 'Foydalanuvchi'}\n"
        f"Hisobdagi mablag': {p.get('balance', 0):,} so'm\n"
        f"Qo'shilgan sana: {p.get('joined_at')}\n\n"
        f"Soat: {status}\n"
        f"Nickdagi soat: {nick_st}\n"
        f"Biodagi soat: {bio_st}\n"
        f"Online rejim: {online_st}\n\n"
        f"Tarif: {t_name} ({t_price:,} so'm / {term})\n"
        f"Tugash sanasi: {exp_txt}"
    ).replace(",", " ")
    send(
        user,
        text,
        rows=[[{"text": "🕐 Soatni sozlash (Ilova)", "web_app": {"url": app_url("soat")}}]],
    )


def send_tariffs_card(user):
    lines, buttons = [], []
    for i, (tid, (name, price)) in enumerate(TARIFF_INFO.items()):
        term = tariff_term(tid)
        money = f"{price:,}".replace(",", " ")
        lines.append(f"• {name}: {money} so'm / {term}, {(i + 1) * 5} ta font")
        buttons.append(button(f"{name}: {money}", f"tarif:{tid}"))
    rows = [buttons[i : i + 2] for i in range(0, len(buttons), 2)]
    rows.append([{"text": "📱 Ilovada ko'rish", "web_app": {"url": app_url("tarif")}}])
    send(user, "🧾 Tariflar (22 ta · 1.5 Yillikgacha · Christmas 🎄):\n\n" + "\n".join(lines), rows)


def send_topup_card(user):
    p = get_soat_profile(user)
    orders[user] = "topup_screenshot"
    text = (
        f"💰 Hisobni to'ldirish\n\n"
        f"Hozirgi balansingiz: {p.get('balance', 0):,} so'm\n"
        f"💳 Karta: {CARD}\n\n"
        "Summani kartaga o'tkazib, chek skrinshotini shu yerga yuboring."
    ).replace(",", " ")
    send(user, text)


def set_commands():
    def menu(items):
        return [{"command": c, "description": d} for c, d in items]

    try:
        tg("setMyCommands", commands=menu(COMMANDS))
        tg(
            "setMyCommands",
            commands=menu(COMMANDS + OWNER_COMMANDS),
            scope={"type": "chat", "chat_id": OWNER_ID},
        )
    except Exception as e:
        print("komandalar:", type(e).__name__, e)


def set_menu_button():
    """Telegram chap pastki Menu tugmasini haqiqiy Mini App URL ga ulaydi."""
    url = app_url()
    if not url.startswith("https://"):
        return
    try:
        tg(
            "setChatMenuButton",
            menu_button={
                "type": "web_app",
                "text": "Ilova",
                "web_app": {"url": url},
            },
        )
        print("Menu button yangilandi:", url)
    except Exception as e:
        print("menu button:", type(e).__name__, e)


def panel():
    state = "✅ yoqilgan" if config["on"] else "⛔ o'chirilgan"
    text = (
        f"⚙️ Boshqaruv paneli\n"
        f"Avtojavob: {state}\n"
        f"Mini App: {config.get('app_url')}\n"
        f"Kanallar: {', '.join(config['channels']) or 'yo‘q'}\n"
        f"Support: {config['support'] or 'yo‘q'}\n"
        f"Zaxira akkauntlar: {', '.join(str(x) for x in sorted(alt_owner_ids())) or 'yo‘q'}\n"
        f"Telefon raqam: {config.get('call_phone') or 'belgilanmagan'}"
    )
    rows = [[button("➕ Kanal qo'shish", "add")]]
    rows += [[button(f"❌ {c}", f"del:{c}")] for c in config["channels"]]
    rows.append([button("👨‍💻 Support o'rnatish", "support")])
    rows.append([button("📱 Mini App URL", "setapp")])
    rows.append([button("Yoqish / o'chirish", "toggle")])
    send(OWNER_ID, text, rows)


def owner_input(text):
    what = waiting.pop(OWNER_ID)
    if what == "info":
        if len(text) > 2500:
            send(OWNER_ID, "Matn 2500 belgidan qisqa bo'lsin.")
        else:
            config["info"] = text
            save_config()
            send(OWNER_ID, "✅ Ma'lumot saqlandi.")
        return
    if what == "setapp":
        url = text.strip()
        if not url.startswith("https://"):
            send(OWNER_ID, "HTTPS bilan boshlanuvchi to'liq URL yuboring.")
        else:
            config["app_url"] = url
            save_config()
            set_menu_button()
            send(OWNER_ID, f"✅ Mini App URL va Menu tugmasi yangilandi:\n{url}")
        return
    name = "@" + text.strip().replace("https://t.me/", "").lstrip("@").strip("/")
    if len(name) < 5 or not name[1:].replace("_", "").isalnum():
        send(OWNER_ID, "Noto'g'ri. @username ko'rinishida yuboring.")
    elif what == "support":
        config["support"] = name
        save_config()
    else:
        try:
            me = tg("getMe")["id"]
            status = tg("getChatMember", chat_id=name, user_id=me)["status"]
        except Exception:
            status = ""
        if status != "administrator":
            send(OWNER_ID, f"Avval botni {name} kanaliga admin qiling.")
        elif name not in config["channels"]:
            config["channels"].append(name)
            save_config()
    panel()


# ---- guruh moderatsiyasi ----
JUDGE = (
    "Guruh xabarini tekshir. Faqat bitta so'z yoz: BAD - agar aniq so'kinish, "
    "haqorat, qo'pollik yoki reklama bo'lsa; aks holda OK."
)


def is_admin(chat, user):
    return tg("getChatMember", chat_id=chat, user_id=user)["status"] in ("creator", "administrator")


def moderate(m):
    chat, user = m["chat"]["id"], m.get("from", {})
    text = m.get("text") or m.get("caption") or ""
    if m.get("is_automatic_forward") or m.get("sender_chat", {}).get("id") == chat:
        return
    if not user or user.get("id") == OWNER_ID:
        return
    if not is_admin(chat, OWNER_ID) or is_admin(chat, user["id"]):
        return
    entities = m.get("entities", []) + m.get("caption_entities", [])
    bad = (
        any(e["type"] in ("url", "text_link") for e in entities)
        or m.get("forward_origin", {}).get("type") == "channel"
    )
    if not bad and text:
        verdict = ask_ai([{"role": "user", "parts": [{"text": text}]}], JUDGE)
        bad = verdict.upper().startswith("BAD")
    if not bad:
        return
    tg("deleteMessage", chat_id=chat, message_id=m["message_id"])
    if "sender_chat" in m:
        tg("banChatSenderChat", chat_id=chat, sender_chat_id=m["sender_chat"]["id"])
        return
    tg("banChatMember", chat_id=chat, user_id=user["id"])
    send(
        OWNER_ID,
        f"🚫 {person(user)}\nbloklandi ({m['chat'].get('title', '')}):\n\n{text[:1000]}",
        [[button("↩️ Blokdan chiqarish", f"unban:{chat}:{user['id']}")]],
    )


def handle_webapp_data(user, raw_data, first_name="", username=""):
    try:
        payload = json.loads(raw_data)
    except Exception:
        return False
    action = payload.get("action")
    p = get_soat_profile(user, first_name, username)
    if action == "soat_config":
        new_cfg = payload.get("config", {})
        if isinstance(new_cfg, dict):
            font = new_cfg.get("fontId", "std_0")
            if font not in SOAT_FONTS or list(SOAT_FONTS).index(font) >= allowed_fonts(user):
                send(user, "🔒 Bu shrift uchun yuqoriroq tarif kerak.")
                return True
            p["config"] = new_cfg
            save_soat()
        cfg = p.get("config", {})
        if cfg.get("enabled") and cfg.get("nickClock"):
            ok, err = soat_on_result(user, quiet=True)
            if ok:
                send(
                    user,
                    f"✅ Soatchi AI yoqildi!\n\n"
                    f"Font: {cfg.get('fontId', 'std_0')}\n"
                    f"Vaqt mintaqasi: {cfg.get('timezone', 'Asia/Tashkent')}\n"
                    f"Bio soat: {'Yoqilgan' if cfg.get('bioClock') else 'O‘chiq'}\n\n"
                    "O'chirish: /soatoff",
                )
            elif err:
                send(user, err)
        else:
            soat_off(user)
        if user != OWNER_ID:
            send(OWNER_ID, f"🕐 {first_name} ({user}) soat sozlamasini yangiladi: {cfg.get('fontId')}")
        return True
    if action == "tariff_request":
        tid = str(payload.get("tariff", "free")).lower()
        activate_tariff(user, tid, first_name, username)
        return True
    if action == "topup_request":
        try:
            amount = max(1000, int(payload.get("amount", 0)))
        except (TypeError, ValueError):
            amount = 5000
        method = str(payload.get("method", "Karta"))[:20]
        orders[user] = "topup_screenshot"
        pending_topups[user] = amount
        send(
            user,
            f"💰 To'lov so'rovi ({method}): {amount:,} so'm\n"
            f"💳 Karta: {CARD}\n\nChek skrinshotini shu yerga yuboring.".replace(",", " "),
        )
        send(
            OWNER_ID,
            f"💳 Yangi to'lov so'rovi: {first_name} (ID {user}) — {amount:,} so'm ({method})".replace(",", " "),
        )
        return True
    if user == OWNER_ID and action == "admin_add_balance":
        try:
            uid = int(payload.get("user_id", user))
            delta = int(payload.get("amount", 0))
        except (TypeError, ValueError):
            return True
        target = get_soat_profile(uid)
        target["balance"] = max(0, int(target.get("balance", 0)) + delta)
        save_soat()
        send(OWNER_ID, f"✅ Admin: ID {uid} balansi {target['balance']:,} so'm.".replace(",", " "))
        return True
    if user == OWNER_ID and action == "admin_set_user":
        try:
            uid = int(payload.get("user_id", 0))
            delta = int(payload.get("amount", 0))
        except (TypeError, ValueError):
            return True
        tid = str(payload.get("tariff", "")).lower()
        if uid > 0:
            target = get_soat_profile(uid)
            target["balance"] = max(0, int(target.get("balance", 0)) + delta)
            if tid in TARIFF_INFO:
                target["tariff"] = tid
                target["tariff_expires_at"] = make_expiry_str(tid)
            save_soat()
            exp_txt = format_expiry_text(target.get("tariff", "free"), target.get("tariff_expires_at", ""))
            send(
                OWNER_ID,
                f"✅ Admin yangiladi: ID {uid}\nBalans: {target['balance']:,} so'm\nTarif: {target['tariff']}\nTugash sanasi: {exp_txt}".replace(",", " "),
            )
            if uid != OWNER_ID:
                try:
                    send(uid, f"🎉 Admin hisobingizni yangiladi!\nBalans: {target['balance']:,} so'm\nTarif: {target['tariff']}\n📅 Tugash sanasi: {exp_txt}".replace(",", " "))
                except Exception:
                    pass
        return True
    if user == OWNER_ID and action == "admin_stats":
        send(OWNER_ID, stats_text())
        return True
    if user == OWNER_ID and action == "admin_set_discount":
        try:
            pct = max(1, min(90, int(payload.get("percent", 0))))
        except (TypeError, ValueError):
            send(OWNER_ID, "Foiz 1–90 oralig'ida bo'lishi kerak.")
            return True
        try:
            hours = max(1, int(payload.get("hours", 24)))
        except (TypeError, ValueError):
            hours = 24
        ends_at = str(payload.get("endsAt") or "").strip()[:16]
        if not ends_at:
            ends_at = (_now_tashkent() + datetime.timedelta(hours=hours)).strftime("%Y-%m-%d %H:%M")
        msg = str(payload.get("message") or "").strip()
        config["discount"] = {"active": True, "percent": pct, "ends_at": ends_at, "message": msg}
        save_config()
        sent = 0
        if payload.get("announce", True):
            sent = broadcast_discount(pct, hours, msg, ends_at)
        send(OWNER_ID, f"🔥 -{pct}% chegirma yoqildi!\n⏰ Tugash: {ends_at.replace('T', ' ')}\n📢 E'lon yuborildi: {sent} ta foydalanuvchi.")
        return True
    if user == OWNER_ID and action == "admin_clear_discount":
        config["discount"] = {"active": False, "percent": 0, "ends_at": "", "message": ""}
        save_config()
        send(OWNER_ID, "✅ Chegirma to'xtatildi. Tariflar odatiy narxga qaytdi.")
        return True
    if user == OWNER_ID and action == "admin_reset_all_balances":
        for rec in soat_users.values():
            rec["balance"] = 0
        save_soat()
        send(OWNER_ID, f"✅ Hamma foydalanuvchilar balansi 0 so'm qilindi ({len(soat_users)} ta).")
        return True
    return False


def stats_text():
    now = _now_tashkent()
    today = now.strftime("%Y-%m-%d")
    week = (now - datetime.timedelta(days=6)).strftime("%Y-%m-%d")
    users = list(soat_users.values())
    joined = lambda d: sum(str(u.get("joined_at", ""))[:10] >= d for u in users)
    left = lambda d: sum(bool(u.get("left_at")) and u["left_at"][:10] >= d for u in users)
    paid = sum(u.get("tariff", "free") != "free" for u in users)
    return (
        f"📊 Statistika\n\n👥 Jami kirgan: {len(users)}\n🚪 Chiqib ketgan (bloklagan): {sum(bool(u.get('left_at')) for u in users)}\n"
        f"\nBugun: +{joined(today)} / -{left(today)}\n7 kun: +{joined(week)} / -{left(week)}\n"
        f"\n💎 Pullik tarifda: {paid}\n💰 Balanslar jami: {sum(int(u.get('balance', 0)) for u in users)} so'm"
    )


def on_my_chat_member(c):
    if c.get("chat", {}).get("type") != "private":
        return
    p = get_soat_profile(c["chat"]["id"], c["chat"].get("first_name", ""), c["chat"].get("username", ""))
    gone = c.get("new_chat_member", {}).get("status") == "kicked"
    p["left_at"] = _now_tashkent().strftime("%Y-%m-%d %H:%M") if gone else ""
    save_soat()


def is_blocked(uid):
    return int(uid) != OWNER_ID and bool(soat_users.get(str(uid), {}).get("blocked"))


def find_user(who):
    who = who.lstrip("@").lower()
    return next((k for k, u in soat_users.items() if k == who or str(u.get("username", "")).lower() == who), None)


def send_all(text):
    sent = failed = 0
    for uid, u in list(soat_users.items()):
        if not uid.isdigit() or u.get("blocked") or u.get("left_at") or int(uid) == OWNER_ID:
            continue
        try:
            send(int(uid), text)
            sent += 1
        except Exception:
            failed += 1
        time.sleep(0.05)
    send(OWNER_ID, f"📢 Xabar yuborildi: {sent} ta. Yetib bormadi: {failed} ta.")


def use_code(user, code):
    c = config.get("codes", {}).get(code.upper())
    if not c or user in c["used"] or len(c["used"]) >= c["limit"]:
        send(user, "❌ Promokod noto'g'ri, tugagan yoki siz uni ishlatgansiz.")
        return
    c["used"].append(user)
    p = get_soat_profile(user)
    p["balance"] = int(p.get("balance", 0)) + c["sum"]
    save_config()
    save_soat()
    send(user, f"🎁 Promokod qabul qilindi: +{c['sum']} so'm. Balans: {p['balance']} so'm.")


BIO_DEFAULT = {
    "140": "Arco Coin va Arco AI asoschisi 🚀 Telegram botlar yarataman | AI yordamchi: @arco_ai_javob_bot | Aloqa: @Ra1kxim",
    "70": "Arco Coin va Arco AI asoschisi | @arco_ai_javob_bot",
}


def sync_owner_bio():
    if config.get("auto_bio_off"):
        return
    uid = str(OWNER_ID)
    cid = soat_users.get(uid, {}).get("biz") or config.get("clocks", {}).get(uid)
    if not cid:
        return
    conn = tg("getBusinessConnection", business_connection_id=cid)  # keshsiz: Premium holati o'zgaradi
    if not (conn.get("rights") or {}).get("can_edit_bio"):
        return
    size = 140 if conn.get("user", {}).get("is_premium") else 70
    bio = _utf16_slice(config.get(f"bio{size}") or BIO_DEFAULT[str(size)], size)
    if config.get("bio_last") != bio:
        tg("setBusinessAccountBio", business_connection_id=cid, bio=bio)
        config["bio_last"] = bio
        save_config()
        send(OWNER_ID, f"✏️ Bio yangilandi ({size} talik):\n{bio}")


def bio_loop():
    while True:
        try:
            sync_owner_bio()
        except Exception as e:
            print("bio:", type(e).__name__, e)
        time.sleep(600)


def report_loop():
    while True:
        try:
            now = _now_tashkent()
            day = now.strftime("%Y-%m-%d")
            if now.hour >= 21 and config.get("report_day") != day:
                send(OWNER_ID, stats_text())
                config["report_day"] = day
                save_config()
        except Exception as e:
            print("hisobot:", type(e).__name__, e)
        time.sleep(300)


ADMIN_HELP = (
    "👑 Admin buyruqlari\n\n/stat - statistika\n"
    "/gift ID_yoki_@username tarif - tarif sovg'a (masalan: /gift @ali vip)\n"
    "/gift ID_yoki_@username summa - pul sovg'a (masalan: /gift @ali 5000)\n"
    "/chegirma foiz boshlanish tugash (masalan: /chegirma 30 01.01.2027 07.01.2027)\n"
    "/chegirma off - chegirmani to'xtatish\n"
    "/xabar matn - hammaga xabar\n"
    "/bio140 matn, /bio70 matn, /bio on, /bio off - avto bio\n"
    "/promokod KOD summa soni (masalan: /promokod YANGIYIL 5000 100)\n"
    "/blok ID_yoki_@username - bloklash\n/ochish ID_yoki_@username - blokdan chiqarish"
)


def admin_command(text):
    a = text.split()
    cmd = a[0].lower() if a else ""
    if cmd == "/admin":
        send(OWNER_ID, ADMIN_HELP)
    elif cmd == "/stat":
        send(OWNER_ID, stats_text())
    elif cmd == "/gift" and len(a) == 3:
        who, what = a[1].lstrip("@").lower(), a[2].lower()
        uid = next((k for k, u in soat_users.items() if k == who or str(u.get("username", "")).lower() == who), None)
        if not uid:
            send(OWNER_ID, "Foydalanuvchi topilmadi. U avval botga /start bosishi kerak.")
        elif what in TARIFF_INFO or what.isdigit():
            handle_webapp_data(OWNER_ID, json.dumps({
                "action": "admin_set_user", "user_id": int(uid),
                "amount": int(what) if what.isdigit() else 0,
                "tariff": "" if what.isdigit() else what,
            }), "", "")
        else:
            send(OWNER_ID, "Tariflar: " + ", ".join(TARIFF_INFO))
    elif cmd == "/chegirma" and a[1:] == ["off"]:
        handle_webapp_data(OWNER_ID, json.dumps({"action": "admin_clear_discount"}), "", "")
    elif cmd == "/chegirma" and len(a) == 4:
        try:
            pct = max(1, min(90, int(a[1])))
            d1 = datetime.datetime.strptime(a[2], "%d.%m.%Y")
            d2 = datetime.datetime.strptime(a[3], "%d.%m.%Y").replace(hour=23, minute=59)
            if d2 < d1 or d2 <= _now_tashkent().replace(tzinfo=None):
                raise ValueError
        except ValueError:
            send(OWNER_ID, "Format: /chegirma 30 01.01.2027 07.01.2027")
            return True
        config["discount"] = {
            "active": True, "percent": pct, "message": "",
            "starts_at": d1.strftime("%Y-%m-%d %H:%M"), "ends_at": d2.strftime("%Y-%m-%d %H:%M"),
        }
        save_config()
        send(OWNER_ID, f"🔥 -{pct}% chegirma saqlandi: {a[2]} dan {a[3]} gacha.")
    elif cmd in ("/bio70", "/bio140") and len(a) > 1:
        size = int(cmd[4:])
        body = text.split(maxsplit=1)[1].strip()
        if _utf16_len(body) > size:
            send(OWNER_ID, f"Matn uzun: {_utf16_len(body)} belgi, chegara {size}.")
        else:
            config[f"bio{size}"] = body
            config["auto_bio_off"] = False
            config["bio_last"] = ""
            save_config()
            send(OWNER_ID, f"✅ {size} talik bio saqlandi.")
            sync_owner_bio()
    elif cmd == "/bio" and a[1:] in (["on"], ["off"]):
        config["auto_bio_off"] = a[1] == "off"
        config["bio_last"] = ""
        save_config()
        send(OWNER_ID, "✅ Avto bio " + ("o'chirildi." if a[1] == "off" else "yoqildi."))
        sync_owner_bio()
    elif cmd == "/xabar" and len(a) > 1:
        body = text.split(maxsplit=1)[1]
        threading.Thread(target=send_all, args=(body,), daemon=True).start()
    elif cmd == "/promokod" and len(a) == 4 and a[2].isdigit() and a[3].isdigit():
        codes = config.setdefault("codes", {})
        code = a[1].upper()
        if code in codes:
            send(OWNER_ID, "Bu kod allaqachon bor, boshqa nom tanlang.")
        else:
            codes[code] = {"sum": int(a[2]), "limit": int(a[3]), "used": []}
            save_config()
            send(OWNER_ID, f"🎁 Promokod tayyor. Foydalanuvchi shunday yozadi: /kod {code}")
    elif cmd in ("/blok", "/ochish") and len(a) == 2:
        uid = find_user(a[1])
        if not uid or int(uid) == OWNER_ID:
            send(OWNER_ID, "Foydalanuvchi topilmadi.")
        else:
            soat_users[uid]["blocked"] = cmd == "/blok"
            save_soat()
            send(OWNER_ID, f"✅ ID {uid} " + ("bloklandi." if cmd == "/blok" else "blokdan chiqarildi."))
    elif cmd in ("/gift", "/chegirma", "/xabar", "/promokod", "/blok", "/ochish"):
        send(OWNER_ID, ADMIN_HELP)
    else:
        return False
    return True


def on_message(m):
    if m["chat"].get("type") in ("group", "supergroup"):
        return moderate(m)
    if m["chat"].get("type") != "private":
        return
    user = m["from"]["id"]
    first_name = m["from"].get("first_name", "")
    username = m["from"].get("username", "")
    text = m.get("text", "")

    if is_blocked(user):
        return
    if text.startswith("/kod "):
        use_code(user, text[5:].strip())
        return

    if "web_app_data" in m:
        raw = m["web_app_data"]["data"]
        if handle_webapp_data(user, raw, first_name, username):
            return
        m = {**m, "text": raw}
        text = raw

    get_soat_profile(user, first_name, username)
    if user == OWNER_ID and admin_command(text):
        return
    if text.startswith("/soatkod "):
        a = text.split()
        if len(a) == 4:
            cfg = dict(get_soat_profile(user).get("config") or {})
            cfg.update(fontId=a[1], format24h=a[2] == "1", timezone=a[3], enabled=True, nickClock=True)
            handle_webapp_data(user, json.dumps({"action": "soat_config", "config": cfg}), first_name, username)
        else:
            send(user, "Kod noto'g'ri. Ilovadan qaytadan nusxalang.")
        return
        text = raw

    if text == "/soaton":
        return soat_on(user)
    if text in ("/font", "Shriftlar 🔤"):
        send(user, "Shriftni bosing:", font_keyboard(user, 0))
        return
    if text == "/soatoff":
        return soat_off(user)

    if text in ("/ilova", "/soat"):
        tab = "soat" if text == "/soat" else None
        send(
            user,
            "📱 ARCO AI — Soatchi AI Mini App",
            rows=[[{"text": "Ilovani ochish", "web_app": {"url": app_url(tab)}}]],
        )
        return

    # ReplyKeyboard tugmalari
    if text == "Mening Hisobim 👤":
        return send_account_card(user, first_name, username)
    if text == "Tariflar 🛍":
        return send_tariffs_card(user)
    if text == "Hisobni To'ldirish 💰":
        return send_topup_card(user)
    if text == "Referral 💸":
        me = BOT_USERNAME or tg("getMe")["username"]
        link = f"https://t.me/{me}?start=ref_{user}"
        return send(
            user,
            f"💸 Referal havolangiz:\n{link}\n\n"
            "1-daraja: 10% bonus\n2-daraja: 5% bonus",
        )
    if text == "Savollar (FAQ) ❓":
        return send(
            user,
            "❓ Tez-tez so'raladigan savollar Mini App ichida to'liq joylashgan:",
            rows=[[{"text": "FAQ ni ochish", "web_app": {"url": app_url("account")}}]],
        )

    if "photo" in m and orders.get(user) in ("screenshot", "topup_screenshot"):
        kind = orders[user]
        orders[user] = "approval"
        label = "To'lov cheki (hisob)" if kind == "topup_screenshot" else "ARCO AI nusxa cheki"
        tg(
            "sendPhoto",
            chat_id=OWNER_ID,
            photo=m["photo"][-1]["file_id"],
            caption=f"💳 {label}: {first_name} (id {user})",
            reply_markup={
                "inline_keyboard": [
                    [
                        button("✅ Tasdiqlash", f"ok_order:{user}:{kind}"),
                        button("❌ Rad etish", f"no_order:{user}"),
                    ]
                ]
            },
        )
        send(user, "✅ Chek qabul qilindi, tasdiqlash kutilmoqda.")
        return

    if text == "/sotib_olish":
        return sell(user)

    if waiting.get(user) == "clone_token" and text:
        waiting.pop(user, None)
        token = text.strip()
        if not TOKEN_RE.match(token):
            waiting[user] = "clone_token"
            send(user, "Noto'g'ri token. @BotFather dan olgan tokenni yuboring.")
            return
        try:
            _local.token = token
            info = tg("getMe")
        except Exception:
            waiting[user] = "clone_token"
            send(user, "Token ishlamadi. Tekshirib qaytadan yuboring.")
            return
        finally:
            _local.token = None
        if token in clone_bots:
            send(user, "Bu bot allaqachon ulangan.")
            return
        clone_bots[token] = user
        save_clones()
        start_clone(token, user)
        send(user, f"🎉 Tayyor! @{info['username']} endi ishlayapti.")
        send(OWNER_ID, f"🆕 Yangi nusxa sotildi: {user} -> @{info['username']}")
        return

    if user == OWNER_ID:
        if text.startswith("/"):
            waiting.pop(user, None)
        if text.startswith("/setapp"):
            parts = text.split(maxsplit=1)
            if len(parts) == 2 and parts[1].startswith("https://"):
                config["app_url"] = parts[1].strip()
                save_config()
                set_menu_button()
                send(user, f"✅ Mini App URL va Menu tugmasi yangilandi:\n{config['app_url']}")
            else:
                waiting[user] = "setapp"
                send(user, f"Hozirgi URL: {config['app_url']}\nYangi HTTPS URL yuboring:")
            return
        if text == "/avatar":
            try:
                set_avatar()
                send(user, "✅ Avatar o'rnatildi.")
            except Exception as e:
                print("avatar:", type(e).__name__, e)
                send(user, "Avatar o'rnatilmadi.")
            return
        if text == "/info":
            waiting[user] = "info"
            send(user, "Hozirgi ma'lumot:\n\n" + config["info"] + "\n\nYangi matn yuboring:")
            return
        if text == "/panel":
            return panel()
        if text == "/hisobot":
            today = datetime.date.today().isoformat()
            replies = stats["replies"] if stats["day"] == today else 0
            now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
            send(
                user,
                f"📊 Hisobot ({now})\n\n"
                f"Bugun javoblar: {replies}\n"
                f"Soatchi AI foydalanuvchilari: {len(soat_users)}\n"
                f"Sotilgan nusxalar: {len(clone_bots)}",
            )
            return
        if text.startswith("/chegirma_ochir"):
            config["discount"] = {"active": False, "percent": 0, "ends_at": "", "message": ""}
            save_config()
            send(user, "✅ Chegirma to'xtatildi. Tariflar odatiy narxga qaytdi.")
            return
        if text.startswith("/chegirma"):
            parts = text.split(None, 3)
            if len(parts) < 3 or not parts[1].isdigit() or not parts[2].isdigit():
                cur = active_discount_info()
                cur_txt = f"Hozir faol: -{cur['percent']}% (tugash: {cur['ends_at']})" if cur else "Hozir chegirma o'chiq."
                send(
                    user,
                    f"{cur_txt}\n\n"
                    "Foydalanish: /chegirma <foiz> <soat> [e'lon matni]\n"
                    "Masalan: /chegirma 2 24 Bugun barcha tariflarga -2% chegirma!\n"
                    "O'chirish: /chegirma_ochir",
                )
                return
            pct = int(parts[1])
            hours = max(1, int(parts[2]))
            if pct < 1 or pct > 90:
                send(user, "Foiz 1 dan 90 gacha bo'lishi kerak.")
                return
            msg = parts[3].strip() if len(parts) >= 4 else f"Barcha tariflarga -{pct}% chegirma amal qilmoqda!"
            ends_at = (_now_tashkent() + datetime.timedelta(hours=hours)).strftime("%Y-%m-%d %H:%M")
            config["discount"] = {"active": True, "percent": pct, "ends_at": ends_at, "message": msg}
            save_config()
            sent = broadcast_discount(pct, hours, msg, ends_at)
            send(user, f"🔥 -{pct}% chegirma yoqildi!\n⏰ Tugash: {ends_at}\n📢 E'lon yuborildi: {sent} ta foydalanuvchiga.")
            return
        if text.startswith("/zaxira_qosh"):
            parts = text.split()
            if len(parts) != 2 or not parts[1].isdigit():
                send(
                    user,
                    "Foydalanish: /zaxira_qosh <user_id>\n"
                    "Zaxira Telegram akkauntingiz ID raqamini kiriting. "
                    "U akkauntda @userinfobot orqali ID sini bilib, "
                    "Sozlamalar → Chat avtomatlashtirish bo'limida botni ulang.",
                )
                return
            aid = int(parts[1])
            lst = [int(x) for x in config.get("alt_owners", []) if str(x).isdigit()]
            if aid not in lst:
                lst.append(aid)
            config["alt_owners"] = lst
            save_config()
            send(user, f"✅ Zaxira akkaunt qo'shildi: {aid}\nEndi bu akkauntda ham ARCO AI to'liq ishlaydi va yangi xabarlar sizga keladi.")
            return
        if text.startswith("/zaxira_ochir"):
            parts = text.split()
            if len(parts) != 2 or not parts[1].isdigit():
                send(user, "Foydalanish: /zaxira_ochir <user_id>")
                return
            aid = int(parts[1])
            config["alt_owners"] = [int(x) for x in config.get("alt_owners", []) if str(x).isdigit() and int(x) != aid]
            save_config()
            send(user, f"✅ Zaxira akkaunt olib tashlandi: {aid}")
            return
        if text.startswith("/zaxira"):
            alts = sorted(alt_owner_ids())
            tel = config.get("call_phone") or "belgilanmagan"
            send(
                user,
                f"🔁 Zaxira akkauntlar (ARCO AI to'liq rejim):\n"
                f"• Ro'yxat: {', '.join(str(x) for x in alts) or 'hali ulanmagan'}\n"
                f"• Telefon raqam: {tel}\n\n"
                f"Ulash tartibi:\n"
                f"1) Zaxira akkauntda Sozlamalar → Chat avtomatlashtirish → botni ulang.\n"
                f"2) Shu yerdan yuboring: /zaxira_qosh <zaxira_id>\n"
                f"3) Telefon raqam qo'shish: /telefon +998901234567\n"
                f"4) O'chirish: /zaxira_ochir <zaxira_id>",
            )
            return
        if text.startswith("/telefon"):
            val = text[len("/telefon"):].strip()
            if not val:
                send(user, f"Hozirgi telefon: {config.get('call_phone') or 'belgilanmagan'}\n\nO'rnatish: /telefon +998901234567\nO'chirish: /telefon ochir")
                return
            if val.lower() in ("ochir", "o'chir", "off", "clear"):
                config["call_phone"] = ""
                save_config()
                send(user, "✅ Telefon raqam olib tashlandi.")
                return
            config["call_phone"] = val[:32]
            save_config()
            send(user, f"✅ Telefon raqam saqlandi: {config['call_phone']}\nZaxira akkauntga yozganlarga ARCO AI shu raqamni beradi.")
            return
        if text.startswith("/addbal"):
            parts = text.split()
            if len(parts) != 3 or not parts[1].isdigit():
                send(user, "Foydalanish: /addbal <user_id> <summa>\nMasalan: /addbal 6546431946 50000")
                return
            try:
                uid, delta = int(parts[1]), int(parts[2])
            except ValueError:
                send(user, "Summa raqam bo'lishi kerak.")
                return
            target = get_soat_profile(uid)
            target["balance"] = max(0, int(target.get("balance", 0)) + delta)
            save_soat()
            send(user, f"✅ ID {uid} yangi balansi: {target['balance']:,} so'm.".replace(",", " "))
            if uid != OWNER_ID:
                try:
                    send(uid, f"💰 Balansingiz to'ldirildi! Yangi balans: {target['balance']:,} so'm.".replace(",", " "))
                except Exception:
                    pass
            return
        if text.startswith("/settarif"):
            parts = text.split()
            if len(parts) != 3 or not parts[1].isdigit() or parts[2].lower() not in TARIFF_INFO:
                send(user, "Foydalanish: /settarif <user_id> <free|...|yearly|christmas|year15>")
                return
            uid, tid = int(parts[1]), parts[2].lower()
            target = get_soat_profile(uid)
            target["tariff"] = tid
            target["tariff_expires_at"] = make_expiry_str(tid)
            save_soat()
            exp_txt = format_expiry_text(tid, target["tariff_expires_at"])
            send(user, f"✅ ID {uid} tarifi: {TARIFF_INFO[tid][0]}\n📅 Tugash sanasi: {exp_txt}")
            if uid != OWNER_ID:
                try:
                    send(uid, f"🎉 Tarifingiz yangilandi: {TARIFF_INFO[tid][0]}!\n📅 Tugash sanasi: {exp_txt}")
                except Exception:
                    pass
            return
        if text == "/users":
            if not soat_users:
                send(user, "Hozircha foydalanuvchilar yo'q.")
                return
            lines = [
                f"• {u.get('id')} ({u.get('name', '?')}) — {u.get('balance', 0):,} so'm · {u.get('tariff', 'free')}"
                for u in list(soat_users.values())[:30]
            ]
            send(user, f"👥 Foydalanuvchilar ({len(soat_users)}):\n\n" + "\n".join(lines).replace(",", " "))
            return
        if text == "/resetall":
            for rec in soat_users.values():
                rec["balance"] = 0
            save_soat()
            send(user, f"✅ Hamma foydalanuvchilar balansi 0 so'm qilindi ({len(soat_users)} ta).")
            return
        if text in ("/on", "/off"):
            config["on"] = text == "/on"
            save_config()
            return panel()
        if user in waiting and text:
            return owner_input(text)

    if text.startswith("/start s-"):
        return soat_link(user, text[7:], first_name, username)

    if text.startswith("/start") or text == "/help":
        if passed(user):
            welcome(user, first_name, username)
        return
    if text == "/lang":
        langs.pop(user, None)
        passed(user)
        return
    if not (text or "voice" in m) or not passed(user):
        return

    t = T[langs[user]]
    if text in QUESTIONS:
        m = {**m, "text": QUESTIONS[text]}
    if not usable(m):
        send(user, t["long"])
        return
    try:
        tg("sendChatAction", chat_id=user, action="typing")
        key = ("bot", user)
        answer = reply_to(
            key,
            m,
            f"(Reply in {t['name']}. Start with [+] if praised, [-] if insulted.)",
            langs[user],
        )
        mood = answer[:3]
        if mood in ("[+]", "[-]"):
            answer = answer[3:].strip() or "🙂"
            history[key][-1]["parts"][0]["text"] = answer
            react(user, m["message_id"], "❤" if mood == "[+]" else "👎")
    except Exception as e:
        print("xato:", type(e).__name__, e)
        answer = ""
    bump_reply()
    out = contact((answer or t["fail"])[:4000])
    send(user, out, entities=links(out), link_preview_options={"is_disabled": True})


def sell(user):
    orders[user] = "screenshot"
    send(
        user,
        f"🤖 ARCO AI nusxasi — {PRICE}\n\n💳 Karta: {CARD}\n\n"
        "To'lovdan so'ng chekning skrinshotini shu yerga yuboring.",
    )


def clone_private(m, owner_id):
    if m["chat"].get("type") != "private":
        return
    user = m["from"]["id"]
    if m.get("text") == "/start":
        send(user, f"Salom, {m['from'].get('first_name', '')}! 🤖 Men AI yordamchiman.")
        return
    if not usable(m):
        return
    key = ("clone", owner_id, user)
    first = key not in greeted
    try:
        tg("sendChatAction", chat_id=user, action="typing")
        answer = reply_to(key, m, "(Birinchi javobda qisqa salomlash.)" if first else "", system=CLONE_SYSTEM)
    except Exception:
        answer = "Hozir javob bera olmadim."
    greeted.add(key)
    footer = f"\n\n— Bu yordamchini ARCO yasagan. {OWNER_USERNAME} ga yozing." if first else ""
    out = contact((answer or "Hozir javob bera olmadim.")[: 4000 - len(footer)]) + footer
    send(user, out, entities=links(out), link_preview_options={"is_disabled": True})


def run_clone(token, owner_id):
    _local.token = token
    offset = 0
    while True:
        try:
            updates = tg(
                "getUpdates",
                offset=offset,
                timeout=50,
                allowed_updates=["message", "business_connection", "business_message", "edited_business_message"],
            )
        except Exception:
            time.sleep(5)
            continue
        for u in updates:
            offset = u["update_id"] + 1
            try:
                if "business_connection" in u:
                    connections[u["business_connection"]["id"]] = u["business_connection"]
                elif "business_message" in u:
                    on_business_message(u["business_message"])
                elif "edited_business_message" in u:
                    on_edited(u["edited_business_message"])
                elif "message" in u:
                    clone_private(u["message"], owner_id)
            except Exception as e:
                print(f"nusxa xato {owner_id}:", type(e).__name__, e)


def start_clone(token, owner_id):
    threading.Thread(target=run_clone, args=(token, owner_id), daemon=True).start()


def load_clones():
    try:
        with open("clones.json") as f:
            data = json.load(f)
    except Exception:
        data = {}
    for token, owner_id in data.items():
        clone_bots[token] = owner_id
        start_clone(token, owner_id)


def save_clones():
    try:
        with open("clones.json", "w") as f:
            json.dump(clone_bots, f)
    except Exception as e:
        print("nusxalar saqlanmadi:", type(e).__name__, e)


def on_callback(q):
    user, data = q["from"]["id"], q["data"]
    first_name = q["from"].get("first_name", "")
    username = q["from"].get("username", "")
    tg("answerCallbackQuery", callback_query_id=q["id"])
    if is_blocked(user):
        return
    if data.startswith("add:") and user == OWNER_ID:
        _, buyer, amt = data.split(":")
        tg("editMessageReplyMarkup", chat_id=user, message_id=q["message"]["message_id"], reply_markup={"inline_keyboard": []})
        p = get_soat_profile(int(buyer))
        p["balance"] = int(p.get("balance", 0)) + int(amt)
        save_soat()
        send(int(buyer), f"✅ Balansingizga +{amt} so'm qo'shildi.")
        send(user, f"✅ ID {buyer}: +{amt} so'm.")
        return

    if data.startswith("font:"):
        pick_font(user, data[5:], first_name, username)
    elif data.startswith("fpage:"):
        try:
            tg(
                "editMessageReplyMarkup",
                chat_id=user,
                message_id=q["message"]["message_id"],
                reply_markup={"inline_keyboard": font_keyboard(user, int(data[6:]))},
            )
        except Exception as e:
            print("font:", type(e).__name__, e)
    elif data.startswith("lang:") and data[5:] in T:
        langs[user] = data[5:]
        if passed(user):
            welcome(user, first_name, username)
    elif data == "check":
        if passed(user):
            welcome(user, first_name, username)
    elif data == "menu:tarif":
        send_tariffs_card(user)
    elif data == "menu:account":
        send_account_card(user, first_name, username)
    elif data == "menu:buy":
        sell(user)
    elif data == "menu:lang":
        langs.pop(user, None)
        passed(user)
    elif data.startswith("tarif:"):
        tid = data.split(":")[1]
        activate_tariff(user, tid, first_name, username)
    elif user == OWNER_ID:
        if data.startswith("ok_order:"):
            parts = data.split(":")
            buyer = int(parts[1])
            kind = parts[2] if len(parts) > 2 else "screenshot"
            if kind == "topup_screenshot":
                orders.pop(buyer, None)
                amount = int(pending_topups.pop(buyer, 0))
                if amount > 0:
                    target = get_soat_profile(buyer)
                    target["balance"] = int(target.get("balance", 0)) + amount
                    save_soat()
                    send(buyer, f"✅ To'lovingiz tasdiqlandi! +{amount:,} so'm.\nYangi balans: {target['balance']:,} so'm.".replace(",", " "))
                    send(user, f"✅ Chek tasdiqlandi: ID {buyer} ga +{amount:,} so'm qo'shildi.".replace(",", " "))
                else:
                    send(buyer, "✅ To'lov chekingiz tasdiqlandi! Balansingiz tez orada yangilanadi.")
                    send(user, f"Chek tasdiqlandi (ID {buyer}). Summani tanlang:", [[button(f"+{v}", f"add:{buyer}:{v}") for v in (5000, 10000, 30000, 50000)]])
            else:
                orders[buyer] = "token"
                waiting[buyer] = "clone_token"
                send(
                    buyer,
                    "✅ To'lov tasdiqlandi! @BotFather dan olgan bot tokeningizni shu yerga yuboring.",
                )
                send(user, "Xaridordan token so'raldi.")
            return
        if data.startswith("no_order:"):
            buyer = int(data.split(":")[1])
            orders.pop(buyer, None)
            pending_topups.pop(buyer, None)
            send(buyer, f"❌ To'lov tasdiqlanmadi. Savol bo'lsa, {OWNER_USERNAME} ga yozing.")
            return
        if data.startswith("unban:"):
            _, chat, uid = data.split(":")
            tg("unbanChatMember", chat_id=int(chat), user_id=int(uid), only_if_banned=True)
            send(user, "✅ Blokdan chiqarildi.")
            return
        if data in ("add", "support", "setapp"):
            waiting[user] = data
            msgs = {
                "add": "Kanal @username'ini yuboring:",
                "support": "Support @username'ini yuboring:",
                "setapp": "Mini App HTTPS URL manzilini yuboring:",
            }
            send(user, msgs[data])
            return
        if data.startswith("del:") and data[4:] in config["channels"]:
            config["channels"].remove(data[4:])
        elif data == "toggle":
            config["on"] = not config["on"]
        save_config()
        panel()


_clock_state = {
    "started_at": 0.0,
    "last_tick_at": 0.0,
    "last_ok_at": 0.0,
    "last_error": "",
    "ticks": 0,
    "users": {},
}
_avatar_cache = {}  # str(uid) -> (ts, bytes_or_None, mime)


def _utf16_len(s):
    return len(str(s or "").encode("utf-16-le")) // 2


def _utf16_slice(s, max_units):
    if max_units <= 0:
        return ""
    out = []
    used = 0
    for ch in str(s or ""):
        u = 2 if ord(ch) > 0xFFFF else 1
        if used + u > max_units:
            break
        out.append(ch)
        used += u
    return "".join(out)


def verify_init_data(init_data):
    if not init_data:
        return None, "initData topilmadi."
    data = dict(urllib.parse.parse_qsl(str(init_data)))
    their_hash = data.pop("hash", "")
    if not their_hash or "auth_date" not in data or "user" not in data:
        return None, "Telegram imzosi noto'g'ri."
    check = "\n".join(f"{k}={v}" for k, v in sorted(data.items()))
    secret = hmac.new(b"WebAppData", BOT_TOKEN.encode(), hashlib.sha256).digest()
    if not hmac.compare_digest(hmac.new(secret, check.encode(), hashlib.sha256).hexdigest(), their_hash):
        return None, "Telegram tekshiruvidan o'tmadi."
    try:
        if time.time() - int(data["auth_date"]) > 86400:
            return None, "Ilova sessiyasi eskirgan, qayta oching."
        uid = int(json.loads(data["user"])["id"])
        if is_blocked(uid):
            return None, "Siz bloklangansiz."
        return uid, ""
    except Exception:
        return None, "Foydalanuvchi ma'lumoti xato."


def get_avatar_bytes(uid):
    uid_s = str(uid).strip()
    if not uid_s.isdigit():
        return None, "image/jpeg"
    now_ts = time.time()
    cached = _avatar_cache.get(uid_s)
    if cached and (now_ts - cached[0]) < 600:
        return cached[1], cached[2]
    try:
        res = tg("getUserProfilePhotos", timeout=10, user_id=int(uid_s), limit=1)
        photos = res.get("photos") or []
        if not photos or not photos[0]:
            _avatar_cache[uid_s] = (now_ts, None, "image/jpeg")
            return None, "image/jpeg"
        best = photos[0][-1]
        data = download(best["file_id"])
        _avatar_cache[uid_s] = (now_ts, data, "image/jpeg")
        return data, "image/jpeg"
    except Exception:
        _avatar_cache[uid_s] = (now_ts, None, "image/jpeg")
        return None, "image/jpeg"


def streak_bio_text(cfg):
    if not cfg.get("streakEnabled"):
        return ""
    title = str(cfg.get("streakTitle") or "").strip()[:24]
    emoji = str(cfg.get("streakEmoji") or "🔥").strip()[:4]
    s_date = str(cfg.get("streakStartDate") or "").strip()[:10]
    if not title or not s_date:
        return ""
    try:
        sd = datetime.datetime.strptime(s_date, "%Y-%m-%d").date()
        today = _now_tashkent().date()
        days = max(1, (today - sd).days + 1)
        return f"{emoji} {title}: {days}-kun"
    except ValueError:
        return ""


def prayer_schedule_hhmm(city_id="tashkent"):
    import math
    lat, lon = UZ_CITIES.get(str(city_id or "tashkent"), UZ_CITIES["tashkent"])
    tz = datetime.timezone(datetime.timedelta(hours=5))
    now = datetime.datetime.now(tz)
    y, m, d = now.year, now.month, now.day
    a = (14 - m) // 12
    yy = y + 4800 - a
    mm = m + 12 * a - 3
    jd = d + ((153 * mm + 2) // 5) + 365 * yy + (yy // 4) - (yy // 100) + (yy // 400) - 32045 - 0.5
    dd = jd - 2451545.0
    g = math.radians((357.529 + 0.98560028 * dd) % 360.0)
    q = (280.459 + 0.98564736 * dd) % 360.0
    L = math.radians(q + 1.915 * math.sin(g) + 0.02 * math.sin(2 * g))
    e = math.radians(23.439 - 0.00000036 * dd)
    decl = math.asin(math.sin(e) * math.sin(L))
    ra = (math.degrees(math.atan2(math.cos(e) * math.sin(L), math.cos(L))) / 15.0) % 24.0
    eq_t = q / 15.0 - ra
    if eq_t > 12:
        eq_t -= 24
    if eq_t < -12:
        eq_t += 24
    noon = 12.0 + 5.0 - lon / 15.0 - eq_t

    def _ha(angle_deg):
        c = (math.sin(math.radians(angle_deg)) - math.sin(math.radians(lat)) * math.sin(decl)) / (
            math.cos(math.radians(lat)) * math.cos(decl)
        )
        if c > 1 or c < -1:
            return 6.0
        return math.degrees(math.acos(c)) / 15.0

    asr_angle = math.degrees(math.atan(1.0 / (2.0 + math.tan(abs(math.radians(lat) - decl)))))
    raw_t = [
        ("Bomdod", round((noon - _ha(-15.0)) * 60)),
        ("Peshin", round((noon + 0.05) * 60)),
        ("Asr", round((noon + _ha(asr_angle)) * 60)),
        ("Shom", round((noon + _ha(-0.833)) * 60)),
        ("Xufton", round((noon + _ha(-15.0)) * 60)),
    ]
    out_t = {}
    for name, mins in raw_t:
        mm2 = mins % 1440
        out_t[f"{mm2 // 60:02d}:{mm2 % 60:02d}"] = name
    return out_t


def ai_bio_from_app(body):
    uid, err = verify_init_data((body or {}).get("initData"))
    if uid is None:
        return {"ok": False, "error": err}
    mood = str((body or {}).get("mood") or "biznes")[:24]
    note = str((body or {}).get("note") or "")[:120]
    name = str((body or {}).get("name") or "")[:40]
    prompt = (
        f"Telegram profil uchun o'zbek tilida 3 ta qisqa (har biri 60 belgidan oshmasin), "
        f"zamonaviy va chiroyli bio matn yoz. Uslub: {mood}. "
        + (f"Qo'shimcha: {note}. " if note else "")
        + (f"Ism: {name}. " if name else "")
        + "Faqat 3 ta qator qaytar, raqam va qo'shtirnoqsiz."
    )
    try:
        raw_txt = ask_ai([{"role": "user", "parts": [{"text": prompt}]}], system="Sen qisqa va zo'r Telegram bio yozuvchi Bio AI yordamchisan.")
        lines = [ln.strip().lstrip("0123456789.-•) ").strip() for ln in str(raw_txt or "").splitlines()]
        bios = [ln[:68] for ln in lines if ln][:3]
        if bios:
            return {"ok": True, "bios": bios}
    except Exception as e:
        print("ai_bio xato:", type(e).__name__, e)
    return {"ok": False, "error": "AI javob bera olmadi."}


def ai_report_from_app(body):
    uid, err = verify_init_data((body or {}).get("initData"))
    if uid is None:
        return {"ok": False, "error": err}
    days = int((body or {}).get("activeDays") or 0)
    feats = int((body or {}).get("activeFeatures") or 0)
    font = str((body or {}).get("topFont") or "Standard")[:32]
    tariff = str((body or {}).get("tariff") or "free")[:16]
    prompt = (
        f"Foydalanuvchi uchun qisqa, iliq va motivatsion o'zbekcha haftalik Hisobot AI yoz (4-5 qator). "
        f"Statistika: faol kun={days}, yoqilgan AI modullar={feats}, top shrift={font}, tarif={tariff}."
    )
    try:
        rep = ask_ai([{"role": "user", "parts": [{"text": prompt}]}], system="Sen ARCO AI ichidagi Hisobot AI tahlilchisisan.")
        if rep:
            return {"ok": True, "report": str(rep).strip()[:800]}
    except Exception as e:
        print("ai_report xato:", type(e).__name__, e)
    return {"ok": False, "error": "AI hisobot tayyorlab bo'lmadi."}


def public_promo_payload():
    disc = active_discount_info() or {"active": False, "percent": 0, "ends_at": "", "message": ""}
    news = config.get("news") if isinstance(config.get("news"), dict) else None
    return {
        "ok": True,
        "discount": {
            "active": bool(disc.get("active")),
            "percent": int(disc.get("percent") or 0),
            "endsAt": str(disc.get("ends_at") or ""),
            "message": str(disc.get("message") or ""),
        },
        "news": news,
    }


def apply_promo_from_app(body):
    uid, err = verify_init_data((body or {}).get("initData"))
    if uid is None:
        return {"ok": False, "error": err}
    if int(uid) != int(OWNER_ID):
        return {"ok": False, "error": "Faqat Owner o'zgartira oladi."}
    action = str((body or {}).get("action") or "set")
    if action == "news":
        title = str((body or {}).get("title") or "Yangi bo'timiz").strip()[:100]
        msg_body = str((body or {}).get("body") or "").strip()[:400]
        config["news"] = {"title": title, "body": msg_body}
        save_config()
        return {"ok": True, "news": config["news"]}
    if action == "clear":
        config["discount"] = {"active": False, "percent": 0, "ends_at": "", "message": ""}
        save_config()
        return {"ok": True, **public_promo_payload()}
    try:
        pct = max(1, min(90, int((body or {}).get("percent", 0))))
    except (TypeError, ValueError):
        return {"ok": False, "error": "Foiz 1–90 oralig'ida bo'lishi kerak."}
    try:
        hours = max(1, int((body or {}).get("hours", 24)))
    except (TypeError, ValueError):
        hours = 24
    ends_at = str((body or {}).get("endsAt") or "").strip()[:16]
    if not ends_at:
        ends_at = (_now_tashkent() + datetime.timedelta(hours=hours)).strftime("%Y-%m-%d %H:%M")
    msg = str((body or {}).get("message") or "").strip()[:280]
    config["discount"] = {"active": True, "percent": pct, "ends_at": ends_at, "message": msg}
    if (body or {}).get("updateNews", True):
        config["news"] = {
            "title": f"🔥 -{pct}% CHEGIRMA AKSIYASI!",
            "body": (msg or f"Barcha tariflarga -{pct}% chegirma amal qilmoqda!") + f" (Muddat: {ends_at.replace('T', ' ')})",
        }
    save_config()
    sent = 0
    if (body or {}).get("announce", True):
        sent = broadcast_discount(pct, hours, msg, ends_at)
    return {"ok": True, "sent": sent, **public_promo_payload()}


class Health(BaseHTTPRequestHandler):
    def _send_json(self, obj, code=200):
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(json.dumps(obj, ensure_ascii=False).encode())

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        qs = urllib.parse.parse_qs(parsed.query)
        if path in ("/", "/index.html") and os.path.isfile("index.html"):
            with open("index.html", "rb") as f:
                body = f.read()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)
            return
        if path == "/promo":
            self._send_json(public_promo_payload())
            return
        if path == "/avatar":
            uid_q = (qs.get("id") or [""])[0]
            img, mime = get_avatar_bytes(uid_q)
            if not img:
                self.send_response(404)
                self.end_headers()
                return
            self.send_response(200)
            self.send_header("Content-Type", mime)
            self.send_header("Cache-Control", "public, max-age=600")
            self.end_headers()
            self.wfile.write(img)
            return
        if path == "/status":
            uid_q = (qs.get("id") or [""])[0]
            ust = _clock_state["users"].get(uid_q, {}) if uid_q else {}
            self._send_json({
                "ok": True,
                "clockRunning": (time.time() - _clock_state["last_tick_at"]) < 30 if _clock_state["last_tick_at"] else False,
                "ticks": _clock_state["ticks"],
                "lastOkAt": _clock_state["last_ok_at"],
                "lastError": ust.get("last_error") or _clock_state["last_error"],
                "activeClock": uid_q in config.get("clocks", {}) if uid_q else False,
                "discount": public_promo_payload()["discount"],
            })
            return
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"ok")

    def do_POST(self):
        path = self.path.split("?")[0]
        try:
            size = int(self.headers.get("Content-Length", 0))
            if size <= 0 or size > 20000:
                self._send_json({"ok": False, "error": "Noto'g'ri so'rov."})
                return
            payload = json.loads(self.rfile.read(size))
            if path == "/soat":
                ok, err = apply_from_app(payload)
                self._send_json({"ok": ok, "error": err})
                return
            if path in ("/me", "/tariff"):
                self._send_json(me_from_app(payload, buy=path == "/tariff"))
                return
            if path == "/promo":
                self._send_json(apply_promo_from_app(payload))
                return
            if path == "/ai_bio":
                self._send_json(ai_bio_from_app(payload))
                return
            if path == "/ai_report":
                self._send_json(ai_report_from_app(payload))
                return
            self._send_json({"ok": False, "error": "Manzil topilmadi."})
        except Exception as e:
            print("http post:", path, type(e).__name__, e)
            self._send_json({"ok": False, "error": "So'rovni o'qib bo'lmadi."})

    def do_HEAD(self):
        self.send_response(200)
        self.end_headers()

    def log_message(self, *args):
        pass


# ---- profil soati (Telegram Business orqali) ----
UZ_CITIES = {
    "tashkent": (41.2995, 69.2401),
    "samarkand": (39.6542, 66.9597),
    "bukhara": (39.7747, 64.4286),
    "andijan": (40.7821, 72.3442),
    "namangan": (40.9983, 71.6726),
    "fergana": (40.3842, 71.7843),
    "karshi": (38.8606, 65.7891),
    "urgench": (41.55, 60.6333),
    "nukus": (42.4602, 59.6166),
}
UZ_WEEKDAYS = ("Dush", "Sesh", "Chor", "Pay", "Jum", "Shan", "Yak")
HIJRI_MONTHS_UZ = (
    "Muharram", "Safar", "Rabiul avval", "Rabiul oxir",
    "Jumadul avval", "Jumadul oxir", "Rajab", "Sha'bon",
    "Ramazon", "Shavvol", "Zulqada", "Zulhijja",
)
VIP_BADGE_SYMBOLS = ("✓", "★", "✦", "♛", "💎")
_usd_cache = {"ts": 0.0, "text": ""}


def has_tariff(uid, min_tid):
    if int(uid) == int(OWNER_ID):
        return True
    tid = check_tariff_expiry(uid)
    ids = list(TARIFF_INFO)
    cur_i = ids.index(tid) if tid in ids else 0
    req_i = ids.index(min_tid) if min_tid in ids else 0
    return cur_i >= req_i


def get_usd_uzs_rate():
    now_ts = time.time()
    if _usd_cache["text"] and (now_ts - _usd_cache["ts"]) < 3600:
        return _usd_cache["text"]
    try:
        req = urllib.request.Request(
            "https://cbu.uz/uz/arkhiv-kursov-valyut/json/USD/",
            headers={"User-Agent": "ARCO-AI-Bot/1.0"},
        )
        with urllib.request.urlopen(req, timeout=8) as r:
            data = json.load(r)
        raw = float(data[0]["Rate"]) if isinstance(data, list) and data else 0.0
        if raw > 0:
            _usd_cache["text"] = f"{round(raw):,} so'm".replace(",", " ")
            _usd_cache["ts"] = now_ts
    except Exception as e:
        print("usd kurs xato:", type(e).__name__, e)
    return _usd_cache["text"]


def hijri_date_uz():
    tz = datetime.timezone(datetime.timedelta(hours=5))
    now = datetime.datetime.now(tz)
    jd = now.date().toordinal() + 1721425
    l = jd - 1948440 + 10632
    n = (l - 1) // 10631
    l = l - 10631 * n + 354
    j = (((10985 - l) // 5316) * ((50 * l) // 17719)) + ((l // 5670) * ((43 * l) // 15238))
    l = l - (((30 - j) // 15) * ((17719 * j) // 50)) - ((j // 16) * ((15238 * j) // 43)) + 29
    m = (24 * l) // 709
    d = l - ((709 * m) // 24)
    y = 30 * n + j - 30
    return f"🌙 {d}-{HIJRI_MONTHS_UZ[max(0, min(11, m - 1))]} {y}"


def next_prayer_text(city_id="tashkent"):
    import math
    lat, lon = UZ_CITIES.get(str(city_id or "tashkent"), UZ_CITIES["tashkent"])
    tz = datetime.timezone(datetime.timedelta(hours=5))
    now = datetime.datetime.now(tz)
    y, m, d = now.year, now.month, now.day
    a = (14 - m) // 12
    yy = y + 4800 - a
    mm = m + 12 * a - 3
    jd = d + ((153 * mm + 2) // 5) + 365 * yy + (yy // 4) - (yy // 100) + (yy // 400) - 32045 - 0.5
    dd = jd - 2451545.0
    g = math.radians((357.529 + 0.98560028 * dd) % 360.0)
    q = (280.459 + 0.98564736 * dd) % 360.0
    L = math.radians(q + 1.915 * math.sin(g) + 0.02 * math.sin(2 * g))
    e = math.radians(23.439 - 0.00000036 * dd)
    decl = math.asin(math.sin(e) * math.sin(L))
    ra = (math.degrees(math.atan2(math.cos(e) * math.sin(L), math.cos(L))) / 15.0) % 24.0
    eq_t = q / 15.0 - ra
    if eq_t > 12:
        eq_t -= 24
    if eq_t < -12:
        eq_t += 24
    noon = 12.0 + 5.0 - lon / 15.0 - eq_t

    def _ha(angle_deg):
        c = (math.sin(math.radians(angle_deg)) - math.sin(math.radians(lat)) * math.sin(decl)) / (
            math.cos(math.radians(lat)) * math.cos(decl)
        )
        if c > 1 or c < -1:
            return 6.0
        return math.degrees(math.acos(c)) / 15.0

    asr_angle = math.degrees(math.atan(1.0 / (2.0 + math.tan(abs(math.radians(lat) - decl)))))
    times = [
        ("Bomdod", round((noon - _ha(-15.0)) * 60)),
        ("Peshin", round((noon + 0.05) * 60)),
        ("Asr", round((noon + _ha(asr_angle)) * 60)),
        ("Shom", round((noon + _ha(-0.833)) * 60)),
        ("Xufton", round((noon + _ha(-15.0)) * 60)),
    ]
    now_min = now.hour * 60 + now.minute
    target = next((t for t in times if t[1] > now_min), None)
    if target:
        diff = target[1] - now_min
    else:
        target = times[0]
        diff = 1440 - now_min + target[1]
    h, mnt = diff // 60, diff % 60
    return f"🕌 {target[0]}gacha {h}s {mnt}d" if h > 0 else f"🕌 {target[0]}gacha {mnt}d"


def custom_countdown_text(name, date_str):
    lbl = (str(name or "Tadbir")).strip()[:28] or "Tadbir"
    try:
        dt = datetime.datetime.strptime(str(date_str or "").strip(), "%Y-%m-%d")
    except ValueError:
        return ""
    tz = datetime.timezone(datetime.timedelta(hours=5))
    target = dt.replace(tzinfo=tz)
    diff = (target - datetime.datetime.now(tz)).total_seconds()
    if diff <= 0:
        return f"🎉 {lbl} bugun!"
    days = int(diff // 86400)
    hrs = int((diff % 86400) // 3600)
    return f"🎯 {lbl}gacha {days} kun {hrs} soat" if days > 0 else f"🎯 {lbl}gacha {hrs} soat"


_eur_cache = {"ts": 0.0, "text": ""}
_btc_cache = {"ts": 0.0, "text": ""}
_wx_cache = {}
_alert_sent = {}  # (uid, kind, day_str) -> True
QUOTES_UZ = ("Bugungi harakat — ertangi natija.", "Kichik qadamlar katta orzularga eltadi.", "Sabr va mehnat hamma narsani yengadi.", "Vaqtni qadrlagan — hayotni qadrlagan.", "Eng yaxshi investitsiya — bilim.")
FACTS_UZ = ("Fakt: Inson yuragi kuniga 100 000 marta uradi.", "Fakt: Asal hech qachon aynimaydi.", "Fakt: Yorug'lik 1 soniyada 300 000 km bosadi.", "Fakt: Bambuk kuniga 90 sm o'sadi.")
JOKES_UZ = ("Dasturchi uxlamaydi, compile kutadi.", "Qahva tugasa, kod ham to'xtaydi.", "Wi-Fi uzilsa, oilani eslab qolamiz.", "Telefon 1% — yorug'lik tezligida zaryadga.")
MULTI_CITIES = (("TAS", "Asia/Tashkent"), ("MSK", "Europe/Moscow"), ("DXB", "Asia/Dubai"), ("LON", "Europe/London"), ("NYC", "America/New_York"))
EMOJI_FRAMES = {"none": ("", ""), "xmas_tree": ("🎄", "🎄"), "xmas_snow": ("❄️", "❄️"), "xmas_santa": ("🎅", "🎁"), "xmas_bell": ("⭐", "🔔"), "xmas_snowman": ("☃️", "❄️"), "bolt": ("⚡", "⚡"), "moon": ("🌙", "🌙"), "spark": ("✨", "✨"), "fire": ("🔥", "🔥"), "crown": ("👑 ", ""), "diamond": ("💎", "💎")}
HOLIDAYS_UZ = {"ramadan": ("🌙", "Ramazon oyi", 2, 8), "women": ("💐", "8-mart", 3, 8), "navruz": ("🌸", "Navro'z", 3, 21), "independence": ("🇺🇿", "Mustaqillik kuni", 9, 1), "knowledge": ("📚", "Yangi o'quv yili", 9, 2), "teachers": ("🎓", "O'qituvchilar kuni", 10, 1)}


def get_eur_uzs_rate():
    now_ts = time.time()
    if _eur_cache["text"] and (now_ts - _eur_cache["ts"]) < 3600:
        return _eur_cache["text"]
    try:
        req = urllib.request.Request("https://cbu.uz/uz/arkhiv-kursov-valyut/json/EUR/", headers={"User-Agent": "ARCO-AI/1.0"})
        with urllib.request.urlopen(req, timeout=8) as r:
            data = json.load(r)
        raw = float(data[0]["Rate"]) if isinstance(data, list) and data else 0.0
        if raw > 0:
            _eur_cache["text"] = f"{round(raw):,} so'm".replace(",", " ")
            _eur_cache["ts"] = now_ts
    except Exception:
        pass
    return _eur_cache["text"]


def get_btc_usd_price():
    now_ts = time.time()
    if _btc_cache["text"] and (now_ts - _btc_cache["ts"]) < 600:
        return _btc_cache["text"]
    try:
        req = urllib.request.Request("https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd", headers={"User-Agent": "ARCO-AI/1.0"})
        with urllib.request.urlopen(req, timeout=8) as r:
            data = json.load(r)
        raw = float((data.get("bitcoin") or {}).get("usd") or 0)
        if raw > 0:
            _btc_cache["text"] = f"${round(raw):,}"
            _btc_cache["ts"] = now_ts
    except Exception:
        pass
    return _btc_cache["text"]


def get_weather_uz(city_id="tashkent"):
    now_ts = time.time()
    cid = str(city_id or "tashkent")
    cached = _wx_cache.get(cid)
    if cached and (now_ts - cached[0]) < 1800:
        return cached[1]
    lat, lon = UZ_CITIES.get(cid, UZ_CITIES["tashkent"])
    try:
        url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true"
        req = urllib.request.Request(url, headers={"User-Agent": "ARCO-AI/1.0"})
        with urllib.request.urlopen(req, timeout=8) as r:
            cw = (json.load(r) or {}).get("current_weather") or {}
        if "temperature" in cw:
            t = round(float(cw["temperature"]))
            wc = int(cw.get("weathercode") or 0)
            ic = "☀️" if wc == 0 else ("⛅" if wc <= 3 else ("🌫" if wc <= 48 else ("🌧" if wc <= 67 else "❄️")))
            txt = f"{ic} {cid.capitalize()} {f'+{t}' if t > 0 else t}°C"
            _wx_cache[cid] = (now_ts, txt)
            return txt
    except Exception:
        pass
    return cached[1] if cached else ""


def season_uz(dt):
    m = dt.month
    return "🌱 Bahor" if 3 <= m <= 5 else ("☀️ Yoz" if 6 <= m <= 8 else ("🍂 Kuz" if 9 <= m <= 11 else "❄️ Qish"))


def year_progress_uz(dt):
    start = datetime.datetime(dt.year, 1, 1, tzinfo=dt.tzinfo)
    end = datetime.datetime(dt.year + 1, 1, 1, tzinfo=dt.tzinfo)
    pct = max(0, min(100, round(((dt - start).total_seconds() / (end - start).total_seconds()) * 100)))
    f = round(pct / 10)
    return ("▓" * f) + ("░" * (10 - f)) + f" {pct}%"


def day_length_uz(city_id="tashkent"):
    import math
    lat, _ = UZ_CITIES.get(str(city_id or "tashkent"), UZ_CITIES["tashkent"])
    now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=5)))
    doy = now.timetuple().tm_yday
    decl = math.radians(23.44 * math.sin(2.0 * math.pi / 365.0 * (doy - 81)))
    ch = (math.sin(math.radians(-0.833)) - math.sin(math.radians(lat)) * math.sin(decl)) / (math.cos(math.radians(lat)) * math.cos(decl))
    ch = max(-1.0, min(1.0, ch))
    hf = 2.0 * math.degrees(math.acos(ch)) / 15.0
    return f"🌅 Kun: {int(hf)}s {round((hf - int(hf)) * 60)}d"


def moon_phase_uz():
    known = datetime.datetime(2000, 1, 6, 18, 14, tzinfo=datetime.timezone.utc)
    days = (datetime.datetime.now(datetime.timezone.utc) - known).total_seconds() / 86400.0
    ph = days % 29.53058867
    if ph < 1.85 or ph > 27.68:
        return "🌑 Yangi oy"
    if ph < 7.38:
        return "🌒 O'suvchi oy"
    if ph < 11.07:
        return "🌓 Birinchi chorak"
    if ph < 14.77:
        return "🌔 To'lishuvchi oy"
    if ph < 16.61:
        return "🌕 To'lin oy"
    return "🌘 Kamayuvchi oy"


def holiday_countdown_uz(hid="navruz"):
    em, nm, mm, dd = HOLIDAYS_UZ.get(str(hid or "navruz"), HOLIDAYS_UZ["navruz"])
    tz = datetime.timezone(datetime.timedelta(hours=5))
    now = datetime.datetime.now(tz)
    tgt = datetime.datetime(now.year, mm, dd, tzinfo=tz)
    if (tgt - now).total_seconds() < -86400:
        tgt = datetime.datetime(now.year + 1, mm, dd, tzinfo=tz)
    diff = (tgt - now).total_seconds()
    return f"{em} Bugun {nm}!" if diff <= 0 else f"{em} {nm}gacha {int(diff // 86400)} kun"


def mood_emoji(hour):
    return "😴" if hour < 6 else ("☕" if hour < 9 else ("💪" if hour < 12 else ("🔥" if hour < 15 else ("🚀" if hour < 18 else ("🌇" if hour < 21 else "🌙")))))


def seasonal_frame(dt):
    if dt.month == 12 or dt.month == 1:
        return ("❄️", "🎄")
    if dt.month == 3:
        return ("🌸", "🌸")
    if dt.month == 9:
        return ("🇺🇿", "🇺🇿")
    return ("✨", "✨")


def soat_stamp(uid):
    cfg = soat_users.get(uid, {}).get("config", {})
    try:
        tz = ZoneInfo(cfg.get("timezone", "Asia/Tashkent"))
    except Exception:
        tz = datetime.timezone(datetime.timedelta(hours=5))
    now_dt = datetime.datetime.now(tz)
    fmt = "%H:%M" if cfg.get("format24h", True) else "%I:%M"
    stamp = now_dt.strftime(fmt)
    font_id = cfg.get("fontId")
    if cfg.get("autoDayNightFont") and (now_dt.hour >= 20 or now_dt.hour < 6) and has_tariff(uid, "premium"):
        nf = cfg.get("nightFontId")
        if nf in SOAT_FONTS:
            font_id = nf
    font = SOAT_FONTS.get(font_id)
    if font:
        digits, prefix, suffix = font
        stamp = prefix + stamp.translate(str.maketrans("0123456789", digits)) + suffix
    city_tag = ""
    if cfg.get("multiCityClock") and has_tariff(uid, "pro"):
        city_tag, c_tz = MULTI_CITIES[int(time.time() // 60) % len(MULTI_CITIES)]
        try:
            now_dt = datetime.datetime.now(ZoneInfo(c_tz))
            stamp = now_dt.strftime(fmt)
            if font:
                stamp = font[1] + stamp.translate(str.maketrans("0123456789", font[0])) + font[2]
        except Exception:
            pass
    if cfg.get("randomDailyFont") and has_tariff(uid, "plus"):
        all_keys = list(SOAT_FONTS)[:allowed_fonts(uid)]
        if all_keys:
            rf = SOAT_FONTS.get(all_keys[now_dt.timetuple().tm_yday % len(all_keys)])
            if rf:
                stamp = rf[1] + now_dt.strftime(fmt).translate(str.maketrans("0123456789", rf[0])) + rf[2]
    parts = [p for p in (city_tag, UZ_WEEKDAYS[now_dt.weekday()] if cfg.get("showWeekday") and has_tariff(uid, "starter") else "", f"H{now_dt.isocalendar()[1]}" if cfg.get("showWeekNumber") and has_tariff(uid, "starter") else "", stamp, "🌙" if cfg.get("nightMoonIcon") and has_tariff(uid, "starter") and (now_dt.hour >= 20 or now_dt.hour < 6) else "") if p]
    out_stamp = " ".join(parts)
    if cfg.get("seasonalFrame") and has_tariff(uid, "pro"):
        pf, sf = seasonal_frame(now_dt)
        out_stamp = f"{pf}{out_stamp}{sf}"
    elif cfg.get("customEmojiFrame") and cfg.get("customEmojiFrame") != "none" and has_tariff(uid, "pro"):
        pf, sf = EMOJI_FRAMES.get(str(cfg.get("customEmojiFrame")), ("", ""))
        out_stamp = f"{pf}{out_stamp}{sf}"
    return out_stamp


FREE_AD = "· @arco_ai_javob_bot bilan soat o'rnating"
FREE_AD_SHORT = "· @arco_ai_javob_bot"


def is_free_tier(uid):
    if int(uid) == int(OWNER_ID):
        return False
    tid = check_tariff_expiry(uid)
    ids = list(TARIFF_INFO)
    return (ids.index(tid) if tid in ids else 0) < 2  # Standard'dan past


def bold(text):
    out = []
    for ch in text:
        c = ord(ch)
        if 0x41 <= c <= 0x5A:
            out.append(chr(0x1D400 + c - 0x41))
        elif 0x61 <= c <= 0x7A:
            out.append(chr(0x1D41A + c - 0x61))
        elif 0x30 <= c <= 0x39:
            out.append(chr(0x1D7CE + c - 0x30))
        else:
            out.append(ch)
    return "".join(out)


def new_year_countdown():
    tz = datetime.timezone(datetime.timedelta(hours=5))  # Toshkent
    now = datetime.datetime.now(tz)
    ny = datetime.datetime(now.year + 1, 1, 1, tzinfo=tz)
    left = ny - now
    if left.total_seconds() <= 0:
        return ""
    h = left.seconds // 3600
    mnt = left.seconds % 3600 // 60
    return f"🎊 Yangi yilgacha {left.days} kun {h} soat {mnt} minut qoldi!"


def bio_wanted(uid):
    cfg = soat_users.get(uid, {}).get("config", {})
    any_bio = bool(cfg.get("bioClock") or cfg.get("bioPrayer") or cfg.get("bioHijri") or cfg.get("bioCustomCountdown") or cfg.get("bioUsdRate") or cfg.get("bioEurRate") or cfg.get("bioBtcPrice") or cfg.get("bioWeather") or cfg.get("bioSeason") or cfg.get("bioYearProgress") or cfg.get("bioDayLength") or cfg.get("bioMoonPhase") or cfg.get("bioHoliday") or cfg.get("bioQuote") or cfg.get("bioFact") or cfg.get("bioJoke") or cfg.get("busyMode") or cfg.get("streakEnabled"))
    return any_bio and has_tariff(uid, "starter")


def set_bio(uid, cid, stamp):
    if str(uid) == str(OWNER_ID) and not config.get("auto_bio_off"):
        return  # egasining bio'sini sync_owner_bio boshqaradi
    """Bio oxiriga soat qo'shadi; o'chirilsa asl matnni qaytaradi."""
    cfg = soat_users.get(uid, {}).get("config", {})
    on = bool(stamp) and bio_wanted(uid)
    if not on and not cfg.get("bio_on"):
        return
    if not (connection(cid).get("rights") or {}).get("can_edit_bio"):
        return
    base = str(cfg.get("bioTemplate", "")).split(" 🕒")[0]
    for old_ad in (FREE_AD, FREE_AD_SHORT, "· @ArcoAI_Bot bilan soat o'rnating"):
        base = base.replace(old_ad, "")
    base = base.strip()
    if cfg.get("bioBold") and on:
        base = bold(base)
    extra_parts = []
    if cfg.get("bioCountdown") and on:
        cd = new_year_countdown()
        if cd:
            extra_parts.append(cd)
    if cfg.get("bioCustomCountdown") and has_tariff(uid, "pro"):
        ccd = custom_countdown_text(cfg.get("customEventName", ""), cfg.get("customEventDate", ""))
        if ccd:
            extra_parts.append(ccd)
    if cfg.get("streakEnabled"):
        st_txt = streak_bio_text(cfg)
        if st_txt:
            extra_parts.append(st_txt)
    if cfg.get("bioPrayer") and has_tariff(uid, "plus"):
        extra_parts.append(next_prayer_text(cfg.get("prayerCity", "tashkent")))
    if cfg.get("bioHijri") and has_tariff(uid, "plus"):
        extra_parts.append(hijri_date_uz())
    now_tz = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=5)))
    doy = now_tz.timetuple().tm_yday
    if cfg.get("bioSeason") and has_tariff(uid, "starter"):
        extra_parts.append(season_uz(now_tz))
    if cfg.get("bioYearProgress") and has_tariff(uid, "standard"):
        extra_parts.append(year_progress_uz(now_tz))
    if cfg.get("bioDayLength") and has_tariff(uid, "plus"):
        extra_parts.append(day_length_uz(cfg.get("prayerCity", "tashkent")))
    if cfg.get("bioMoonPhase") and has_tariff(uid, "plus"):
        extra_parts.append(moon_phase_uz())
    if cfg.get("bioHoliday") and has_tariff(uid, "plus"):
        extra_parts.append(holiday_countdown_uz(cfg.get("selectedHoliday", "navruz")))
    if cfg.get("bioWeather") and has_tariff(uid, "plus"):
        wx = get_weather_uz(cfg.get("prayerCity", "tashkent"))
        if wx:
            extra_parts.append(wx)
    if cfg.get("bioUsdRate") and has_tariff(uid, "ultra"):
        rate_txt = get_usd_uzs_rate()
        if rate_txt:
            extra_parts.append(f"💵 1$ = {rate_txt}")
    if cfg.get("bioEurRate") and has_tariff(uid, "ultra"):
        eur_txt = get_eur_uzs_rate()
        if eur_txt:
            extra_parts.append(f"💶 1€ = {eur_txt}")
    if cfg.get("bioBtcPrice") and has_tariff(uid, "diamond"):
        btc_txt = get_btc_usd_price()
        if btc_txt:
            extra_parts.append(f"₿ {btc_txt}")
    if cfg.get("bioQuote") and has_tariff(uid, "starter"):
        extra_parts.append("💬 " + QUOTES_UZ[doy % len(QUOTES_UZ)])
    if cfg.get("bioFact") and has_tariff(uid, "standard"):
        extra_parts.append(FACTS_UZ[doy % len(FACTS_UZ)])
    if cfg.get("bioJoke") and has_tariff(uid, "standard"):
        extra_parts.append("😄 " + JOKES_UZ[doy % len(JOKES_UZ)])
    if cfg.get("busyMode") and has_tariff(uid, "standard"):
        en_flip = cfg.get("bilingualBio") and has_tariff(uid, "pro") and (now_tz.minute % 2 == 1)
        extra_parts.append("Busy right now" if en_flip else "Hozir bandman")
    if extra_parts:
        prefix_txt = " ".join(extra_parts)
        base = (prefix_txt + " " + base).strip() if base else prefix_txt
    tail = f" 🕒 {stamp}" if on else ""
    ad = ""
    if is_free_tier(uid):
        ad = f" {FREE_AD}" if len(tail) + len(FREE_AD) + 1 <= 70 else f" {FREE_AD_SHORT}"
    prev_on = bool(cfg.get("bio_on"))
    max_base = max(0, 70 - _utf16_len(tail) - _utf16_len(ad))
    bio = _utf16_slice((_utf16_slice(base, max_base).strip() + ad + tail).strip(), 70)
    try:
        tg("setBusinessAccountBio", timeout=20, business_connection_id=cid, bio=bio)
    except Exception as e:
        msg_l = str(e).lower()
        if "not modified" not in msg_l:
            raise
    if prev_on != on:
        cfg["bio_on"] = on
        save_soat()


def set_clock(cid, stamp):
    user = connection(cid)["user"]
    cfg = soat_users.get(str(user["id"]), {}).get("config", {})
    name = (user.get("first_name") or "ARCO").strip()
    if cfg.get("nameEdited") and str(cfg.get("displayName", "")).strip():
        name = str(cfg["displayName"]).strip()
    uid_s = str(user["id"])
    now_h = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=5))).hour
    if cfg.get("moodEmoji") and has_tariff(uid_s, "starter"):
        name = f"{mood_emoji(now_h)} {name}"
    if cfg.get("busyMode") and has_tariff(uid_s, "standard"):
        name = f"⛔ {name}"
    if cfg.get("vipBadge") and has_tariff(uid_s, "vip"):
        sym = str(cfg.get("vipBadgeSymbol", "✓"))
        if sym in VIP_BADGE_SYMBOLS:
            name = f"{name} {sym}"
    name = (name or "ARCO")[:64]
    sep = str(cfg.get("separator", "")).strip()[:3]
    last_name = (f"{sep} {stamp}".strip() if stamp else "")[:64]
    try:
        tg("setBusinessAccountName", timeout=20, business_connection_id=cid, first_name=name, last_name=last_name)
    except Exception as e:
        msg_l = str(e).lower()
        if "not modified" not in msg_l:
            raise


def soat_on_result(user, quiet=False):
    uid = str(user)
    cid = soat_users.get(uid, {}).get("biz") or config.get("clocks", {}).get(uid)
    if not cid:
        msg = "Hozircha bot Business (Chat avtomatlashtirish) bo'limiga ulanmagan."
        if not quiet:
            send(user, msg)
        return False, msg
    try:
        connections.pop(cid, None)
        conn = connection(cid)
        if not (conn["is_enabled"] and (conn.get("rights") or {}).get("can_edit_name")):
            msg = "Botga ruxsat bering: Chat avtomatlashtirish → Profilni boshqarish → Ismni o'zgartirish. Keyin /soaton yuboring."
            if not quiet:
                send(user, msg)
            return False, msg
        stamp = soat_stamp(uid)
        set_clock(cid, stamp)
        if bio_wanted(uid) and not (conn.get("rights") or {}).get("can_edit_bio"):
            send(user, "Bio'dagi soat uchun ruxsat bering: Chat avtomatlashtirish → Profilni boshqarish → Bio'ni o'zgartirish.")
        set_bio(uid, cid, stamp)
    except Exception as e:
        print("soat:", type(e).__name__, e)
        msg = f"Soat o'rnatilmadi. Xato: {type(e).__name__} {e}"
        if not quiet:
            send(user, msg)
        return False, msg
    config.setdefault("clocks", {})[uid] = cid
    config.setdefault("cfgs", {})[uid] = dict(
        soat_users.get(uid, {}).get("config", {}),
        tariff=soat_users.get(uid, {}).get("tariff", "free"),
    )
    save_config()
    if not quiet:
        send(user, "✅ Soat yoqildi. O'chirish: /soatoff")
    return True, ""


def soat_on(user, quiet=False):
    soat_on_result(user, quiet=quiet)


def soat_off(user):
    cid = config.get("clocks", {}).pop(str(user), None)
    if cid:
        save_config()
        try:
            set_clock(cid, "")
            set_bio(str(user), cid, "")
        except Exception as e:
            print("soat:", type(e).__name__, e)
    send(user, "⛔ Soat o'chirildi.")


def soat_link(user, code, first_name="", username=""):
    """Mini App havolasidan kelgan sozlama: s-off yoki s-<font>-<24>-<mintaqa>."""
    cfg = get_soat_profile(user, first_name, username).setdefault("config", {})
    if code == "s-off":
        cfg["enabled"] = False
        save_soat()
        return soat_off(user)
    parts = code.split("-", 3)
    if len(parts) != 4 or parts[1] not in SOAT_FONTS:
        send(user, "Sozlama o'qilmadi. Ilovadan qaytadan yuboring.")
        return
    if list(SOAT_FONTS).index(parts[1]) >= allowed_fonts(user):
        send(user, "🔒 Bu shrift uchun yuqoriroq tarif kerak.")
        return
    cfg.update(
        enabled=True,
        nickClock=True,
        fontId=parts[1],
        format24h=parts[2] == "1",
        timezone=parts[3].replace("-", "/", 1),
    )
    save_soat()
    ok, _ = soat_on_result(user, quiet=True)
    if ok:
        send(user, "✅ Soat yoqildi. O'chirish: /soatoff")


def allowed_fonts(user):
    if int(user) == int(OWNER_ID):
        return len(SOAT_FONTS)
    tid = check_tariff_expiry(user)
    ids = list(TARIFF_INFO)
    idx = ids.index(tid) if tid in ids else 0
    if idx >= 21:
        return len(SOAT_FONTS)
    if idx == 20:
        return min(len(SOAT_FONTS), 212)
    return min(len(SOAT_FONTS), (idx + 1) * 10)


def font_keyboard(user, page):
    ids = list(SOAT_FONTS)
    pages = (len(ids) + 9) // 10
    page %= pages
    buttons = []
    for i in range(page * 10, min(page * 10 + 10, len(ids))):
        digits, prefix, suffix = SOAT_FONTS[ids[i]]
        label = prefix + "12:45".translate(str.maketrans("0123456789", digits)) + suffix
        if i >= allowed_fonts(user):
            label = "🔒 " + label
        buttons.append(button(label, f"font:{ids[i]}"))
    rows = [buttons[i : i + 2] for i in range(0, len(buttons), 2)]
    rows.append([
        button("⬅️", f"fpage:{(page - 1) % pages}"),
        button(f"{page + 1}/{pages}", f"fpage:{page}"),
        button("➡️", f"fpage:{(page + 1) % pages}"),
    ])
    return rows


def pick_font(user, font_id, first_name="", username=""):
    if font_id not in SOAT_FONTS:
        return
    if list(SOAT_FONTS).index(font_id) >= allowed_fonts(user):
        send(user, "🔒 Bu shrift uchun yuqoriroq tarif kerak.")
        return
    cfg = get_soat_profile(user, first_name, username).setdefault("config", {})
    cfg.update(fontId=font_id, enabled=True, nickClock=True)
    save_soat()
    soat_on(user)


def apply_from_app(body):
    """Mini App so'rovi: Telegram imzosini tekshirib, soatni darhol qo'yadi."""
    if not isinstance(body, dict):
        return False, "So'rov formati noto'g'ri."
    user, v_err = verify_init_data(body.get("initData"))
    if user is None:
        return False, v_err
    new = body.get("config") or {}
    if not isinstance(new, dict):
        return False, "Sozlama formati noto'g'ri."
    cfg = get_soat_profile(user).setdefault("config", {})
    if not (new.get("enabled") and new.get("nickClock")):
        cfg["enabled"] = False
        save_soat()
        soat_off(user)
        return True, ""
    font = new.get("fontId")
    if font not in SOAT_FONTS:
        return False, "Shrift topilmadi."
    if list(SOAT_FONTS).index(font) >= allowed_fonts(user):
        return False, "Bu shrift uchun yuqoriroq tarif kerak."
    cfg.update(
        enabled=True,
        nickClock=True,
        fontId=font,
        format24h=bool(new.get("format24h", True)),
        timezone=str(new.get("timezone", "Asia/Tashkent"))[:40],
        bioClock=bool(new.get("bioClock")),
        bioBold=bool(new.get("bioBold")),
        bioCountdown=bool(new.get("bioCountdown")),
        showWeekday=bool(new.get("showWeekday")),
        bioPrayer=bool(new.get("bioPrayer")),
        prayerCity=str(new.get("prayerCity", "tashkent"))[:20],
        bioHijri=bool(new.get("bioHijri")),
        bioCustomCountdown=bool(new.get("bioCustomCountdown")),
        customEventName=str(new.get("customEventName", ""))[:28],
        customEventDate=str(new.get("customEventDate", ""))[:12],
        bioUsdRate=bool(new.get("bioUsdRate")),
        autoDayNightFont=bool(new.get("autoDayNightFont")),
        nightFontId=str(new.get("nightFontId", "mono_0"))[:20],
        vipBadge=bool(new.get("vipBadge")),
        vipBadgeSymbol=str(new.get("vipBadgeSymbol", "✓"))[:4],
        disconnectAlert=bool(new.get("disconnectAlert", True)),
        bioSeason=bool(new.get("bioSeason")),
        showWeekNumber=bool(new.get("showWeekNumber")),
        bioYearProgress=bool(new.get("bioYearProgress")),
        bioDayLength=bool(new.get("bioDayLength")),
        bioMoonPhase=bool(new.get("bioMoonPhase")),
        bioHoliday=bool(new.get("bioHoliday")),
        selectedHoliday=str(new.get("selectedHoliday", "navruz"))[:20],
        bioWeather=bool(new.get("bioWeather")),
        bioEurRate=bool(new.get("bioEurRate")),
        bioBtcPrice=bool(new.get("bioBtcPrice")),
        multiCityClock=bool(new.get("multiCityClock")),
        bilingualBio=bool(new.get("bilingualBio")),
        bioQuote=bool(new.get("bioQuote")),
        bioFact=bool(new.get("bioFact")),
        bioJoke=bool(new.get("bioJoke")),
        moodEmoji=bool(new.get("moodEmoji")),
        busyMode=bool(new.get("busyMode")),
        randomDailyFont=bool(new.get("randomDailyFont")),
        nightMoonIcon=bool(new.get("nightMoonIcon")),
        seasonalFrame=bool(new.get("seasonalFrame")),
        customEmojiFrame=str(new.get("customEmojiFrame", "none"))[:16],
        expiryAlert=bool(new.get("expiryAlert", True)),
        lowBalanceAlert=bool(new.get("lowBalanceAlert", True)),
        dailyOkReport=bool(new.get("dailyOkReport")),
        aiIncludeTime=bool(new.get("aiIncludeTime")),
        reminderEnabled=bool(new.get("reminderEnabled")),
        reminderTime=str(new.get("reminderTime", "08:00"))[:5],
        reminderText=str(new.get("reminderText", ""))[:60],
        bioTemplate=str(new.get("bioTemplate", ""))[:70],
        separator=str(new.get("separator", ""))[:5],
        displayName=str(new.get("displayName", ""))[:64],
        nameEdited=bool(new.get("nameEdited")),
        prayerNotifyEnabled=bool(new.get("prayerNotifyEnabled")),
        streakEnabled=bool(new.get("streakEnabled")),
        streakTitle=str(new.get("streakTitle", ""))[:24],
        streakEmoji=str(new.get("streakEmoji", "🔥"))[:4],
        streakStartDate=str(new.get("streakStartDate", ""))[:10],
        weeklyAiReport=bool(new.get("weeklyAiReport")),
    )
    save_soat()
    return soat_on_result(user, quiet=True)


def restore_clocks():
    for uid, saved in config.get("cfgs", {}).items():
        fresh = uid not in soat_users  # server fayli o'chgan
        p = get_soat_profile(int(uid))
        if fresh:
            p["config"] = {k: v for k, v in saved.items() if k != "tariff"}
            p["tariff"] = saved.get("tariff", "free")


def clock_loop():
    last_name, last_bio, wait_name, wait_bio = {}, {}, {}, {}
    _clock_state["started_at"] = time.time()
    print("clock_loop ishga tushdi!")
    while True:
        try:
            _clock_state["last_tick_at"] = time.time()
            _clock_state["ticks"] += 1
            for uid, cid in list(config.get("clocks", {}).items()):
                ust = _clock_state["users"].setdefault(uid, {"last_ok_at": 0.0, "last_error": ""})
                try:
                    cfg = soat_users.get(uid, {}).get("config", {})
                    stamp = soat_stamp(uid)
                    now_al = _now_tashkent()
                    day_k = now_al.strftime("%Y-%m-%d")
                    if cfg.get("expiryAlert", True) and has_tariff(uid, "standard"):
                        exp_s = soat_users.get(uid, {}).get("tariff_expires_at", "")
                        if exp_s and not _alert_sent.get((uid, "exp", day_k)):
                            try:
                                diff_h = (datetime.datetime.strptime(exp_s, "%Y-%m-%d %H:%M") - now_al).total_seconds() / 3600.0
                                if 0 < diff_h <= 24:
                                    send(int(uid), f"⏰ Eslatma: tarifingiz tugashiga {int(diff_h)} soat qoldi ({exp_s}).")
                                    _alert_sent[(uid, "exp", day_k)] = True
                            except Exception:
                                pass
                    if cfg.get("dailyOkReport") and has_tariff(uid, "pro") and now_al.strftime("%H:%M") == "09:00":
                        if not _alert_sent.get((uid, "ok", day_k)):
                            send(int(uid), "✅ Kunlik hisobot: Soatchi AI faol va hammasi joyida ishlayapti.")
                            _alert_sent[(uid, "ok", day_k)] = True
                    if cfg.get("reminderEnabled") and has_tariff(uid, "pro") and now_al.strftime("%H:%M") == str(cfg.get("reminderTime", "08:00")):
                        if not _alert_sent.get((uid, "rem", day_k)):
                            send(int(uid), f"🔔 Eslatma: {cfg.get('reminderText', 'Rejalaringizni tekshiring')}")
                            _alert_sent[(uid, "rem", day_k)] = True
                    if cfg.get("prayerNotifyEnabled"):
                        hhmm_now = now_al.strftime("%H:%M")
                        p_name = prayer_schedule_hhmm(cfg.get("prayerCity", "tashkent")).get(hhmm_now)
                        if p_name and not _alert_sent.get((uid, "namoz", day_k, p_name)):
                            _alert_sent[(uid, "namoz", day_k, p_name)] = True
                            send(int(uid), f"🕌 Namoz AI eslatmasi: {p_name} vaqti kirdi ({hhmm_now}).")
                    if cfg.get("weeklyAiReport") and now_al.weekday() == 6 and now_al.strftime("%H:%M") == "20:00":
                        if not _alert_sent.get((uid, "weekly", day_k)):
                            _alert_sent[(uid, "weekly", day_k)] = True
                            send(int(uid), f"📊 Haftalik Hisobot AI:\n• Tarif: {soat_users.get(uid, {}).get('tariff', 'free')}\n• Shrift: {cfg.get('fontId', 'std_0')}\n• Soatchi AI barqaror ishlamoqda. Yangi haftangiz omadli o'tsin!")
                    name_sig = (
                        stamp,
                        cfg.get("displayName", ""),
                        bool(cfg.get("nameEdited")),
                        cfg.get("separator", ""),
                        bool(cfg.get("moodEmoji")),
                        bool(cfg.get("busyMode")),
                        bool(cfg.get("vipBadge")),
                        str(cfg.get("vipBadgeSymbol", "")),
                    )
                    bio_sig = (
                        stamp,
                        cfg.get("bioTemplate", ""),
                        bool(cfg.get("bioBold")),
                        bool(cfg.get("bioCountdown")),
                        bool(cfg.get("bioClock")),
                        bool(cfg.get("bioPrayer")),
                        str(cfg.get("prayerCity", "tashkent")),
                        bool(cfg.get("bioHijri")),
                        bool(cfg.get("bioCustomCountdown")),
                        str(cfg.get("customEventName", "")),
                        str(cfg.get("customEventDate", "")),
                        bool(cfg.get("bioUsdRate")),
                        bool(cfg.get("bioEurRate")),
                        bool(cfg.get("bioBtcPrice")),
                        bool(cfg.get("bioWeather")),
                        bool(cfg.get("bioSeason")),
                        bool(cfg.get("bioYearProgress")),
                        bool(cfg.get("bioDayLength")),
                        bool(cfg.get("bioMoonPhase")),
                        bool(cfg.get("bioHoliday")),
                        str(cfg.get("selectedHoliday", "navruz")),
                        bool(cfg.get("bioQuote")),
                        bool(cfg.get("bioFact")),
                        bool(cfg.get("bioJoke")),
                        bool(cfg.get("busyMode")),
                        bool(cfg.get("bilingualBio")),
                        bool(cfg.get("streakEnabled")),
                        str(cfg.get("streakTitle", "")),
                        str(cfg.get("streakStartDate", "")),
                    )
                    now_ts = time.time()
                    # 1) Ismdagi soatni alohida yangilash (bio xatosi soatni to'xtatib qo'ymaydi!)
                    if last_name.get(uid) != name_sig and now_ts >= wait_name.get(uid, 0):
                        try:
                            set_clock(cid, stamp)
                            last_name[uid] = name_sig
                            ust["last_ok_at"] = time.time()
                            ust["last_error"] = ""
                            _clock_state["last_ok_at"] = ust["last_ok_at"]
                            _clock_state["last_error"] = ""
                        except Exception as e:
                            retry = getattr(e, "retry_after", 0)
                            delay = (retry + 2) if retry > 0 else 20
                            if "business_connection_invalid" in str(e).lower():
                                connections.pop(cid, None)
                                config.get("clocks", {}).pop(uid, None)
                                save_config()
                                p_d = soat_users.get(uid)
                                if p_d is not None:
                                    p_d["biz"] = ""
                                    save_soat()
                                k_d = (uid, "disc", _now_tashkent().strftime("%Y-%m-%d %H"))
                                if not _alert_sent.get(k_d):
                                    _alert_sent[k_d] = True
                                    notify_business_disconnected(int(uid), reason="removed")
                                delay = 60
                            wait_name[uid] = time.time() + delay
                            ust["last_error"] = str(e)[:180]
                            _clock_state["last_error"] = ust["last_error"]
                            print("soat-name:", uid, type(e).__name__, e)
                    # 2) Bio'ni alohida yangilash
                    if last_bio.get(uid) != bio_sig and now_ts >= wait_bio.get(uid, 0):
                        try:
                            set_bio(uid, cid, stamp)
                            last_bio[uid] = bio_sig
                            ust["last_ok_at"] = time.time()
                        except Exception as e:
                            retry = getattr(e, "retry_after", 0)
                            delay = (retry + 2) if retry > 0 else 30
                            wait_bio[uid] = time.time() + delay
                            print("soat-bio:", uid, type(e).__name__, e)
                except Exception as e:
                    ust["last_error"] = str(e)[:180]
                    _clock_state["last_error"] = ust["last_error"]
                    print("soat-user:", uid, type(e).__name__, e)
        except Exception as e:
            _clock_state["last_error"] = str(e)[:180]
            print("clock_loop outer xato:", type(e).__name__, e)
        time.sleep(5)


def notify_business_disconnected(user_id, reason="removed"):
    if reason == "rights":
        text = (
            "⚠️ Diqqat! Botning profilni o'zgartirish ruxsati o'chirib qo'yildi.\n"
            "Soat ishlashi uchun Telegram Sozlamalar → Chat avtomatlashtirish bo'limida "
            "botga «Ismni o'zgartirish» ruxsatini qaytadan bering."
        )
    else:
        text = (
            "⚠️ Bot profilingizdan uzildi (Chat avtomatlashtirish / Business'dan olib tashlandi).\n"
            "Soat va avtojavob yana ishlashi uchun Telegram Sozlamalar → Chat avtomatlashtirish "
            "bo'limida botni o'chirib, qayta ulang."
        )
    try:
        send(int(user_id), text)
    except Exception as e:
        print("disconnect alert xato:", type(e).__name__, e)


def on_connection(c):
    connections[c["id"]] = c
    uid = str(c["user"]["id"])
    prof = get_soat_profile(c["user"]["id"], c["user"].get("first_name", ""))
    if not c.get("is_enabled", True):
        had_link = bool(prof.get("biz")) or (uid in config.get("clocks", {}))
        prof["biz"] = ""
        save_soat()
        if uid in config.get("clocks", {}):
            config["clocks"].pop(uid, None)
            save_config()
        if had_link or prof.get("config", {}).get("disconnectAlert", True):
            notify_business_disconnected(c["user"]["id"], reason="removed")
        return
    prof["biz"] = c["id"]
    save_soat()
    rights = c.get("rights") or {}
    if uid in config.get("clocks", {}):
        config["clocks"][uid] = c["id"]
        save_config()
        if not rights.get("can_edit_name"):
            k = (uid, "rights", _now_tashkent().strftime("%Y-%m-%d %H"))
            if not _alert_sent.get(k):
                _alert_sent[k] = True
                notify_business_disconnected(c["user"]["id"], reason="rights")


def handle(u):
    if "business_connection" in u:
        on_connection(u["business_connection"])
    elif "business_message" in u:
        remember(u["business_message"])
        on_business_message(u["business_message"])
    elif "edited_business_message" in u:
        on_edited(u["edited_business_message"])
    elif "deleted_business_messages" in u:
        on_deleted(u["deleted_business_messages"])
    elif "edited_message" in u:
        if u["edited_message"].get("chat", {}).get("type") in ("group", "supergroup"):
            moderate(u["edited_message"])
    elif "contact" in u.get("message", {}):
        m = u["message"]
        who = m["from"]["id"]
        if m["contact"].get("user_id") == who:
            contacts.add(who)
            tg("sendMessage", chat_id=who, text="✅ Rahmat!", reply_markup=reply_menu_keyboard(who))
    elif "message" in u:
        on_message(u["message"])
    elif "my_chat_member" in u:
        on_my_chat_member(u["my_chat_member"])
    elif "callback_query" in u:
        on_callback(u["callback_query"])


def main():
    global BOT_USERNAME
    port = int(os.environ.get("PORT", 10000))
    server = ThreadingHTTPServer(("0.0.0.0", port), Health)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        BOT_USERNAME = tg("getMe").get("username", "")
    except Exception:
        BOT_USERNAME = ""
    try:
        tg("deleteWebhook", timeout=15, drop_pending_updates=False)
    except Exception as e:
        print("deleteWebhook:", type(e).__name__, e)
    load_config()
    load_soat()
    set_commands()
    set_menu_button()
    load_clones()
    restore_clocks()
    threading.Thread(target=clock_loop, daemon=True).start()
    threading.Thread(target=report_loop, daemon=True).start()
    threading.Thread(target=bio_loop, daemon=True).start()
    offset = 0
    while True:
        try:
            updates = tg(
                "getUpdates",
                offset=offset,
                timeout=50,
                allowed_updates=[
                    "message", "edited_message", "callback_query",
                    "business_connection", "business_message",
                    "edited_business_message", "deleted_business_messages", "my_chat_member",
                ],
            )
        except Exception as e:
            print("getUpdates:", type(e).__name__, e)
            time.sleep(5)
            continue
        for u in updates:
            offset = u["update_id"] + 1
            try:
                handle(u)
            except Exception as e:
                print("xato:", type(e).__name__, e)


if __name__ == "__main__":
    main()
