# Stok kuzatuvchi Telegram bot (o'zbekcha)

**Stack:** Python 3.10+, `aiogram` 3.x, SQLite (`bot.db`, avtomatik yaratiladi).

## Ishga tushirish
1. `pip install -r requirements.txt`
2. `.env.example` ni `.env` ga nusxalang va to'ldiring (@BotFather tokeni, kanal/chat).
3. Botni **kanal va chatga admin** qiling (aks holda `getChatMember` ishlamaydi).
4. (Ixtiyoriy) `banner.jpg` ni bot yoniga qo'ying.
5. `python bot.py`

## Test (simulyatsiya)
`STOCK_SOURCE=sim` — har `SIM_INTERVAL` (300) soniyada yangi stok. Tez sinash uchun `SIM_INTERVAL=30`, `POLL_SECONDS=5` qiling.

## Haqiqiy manba ulash
`STOCK_SOURCE=api`, `STOCK_API_URL=...` va `bot.py` dagi `fetch_api_stock()` ichida JSON maydonlarini moslang
(`>>> HAQIQIY MANBA ULASH JOYI <<<`). Boshqa o'yin uchun `GAME_NAME` va `CATALOG` / `RARITIES` ni o'zgartiring.

## Filtr mantiqi
Bo'sh filtr = hammasi. Tuxum, noyoblik, biom — uchalasi ham mos kelsa bildirishnoma keladi.
