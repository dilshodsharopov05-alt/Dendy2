import asyncio
import base64
import json
import logging
import os
import re
from aiohttp import web, ClientSession
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandStart
from aiogram.types import (
    WebAppInfo,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    ReplyKeyboardMarkup,
    KeyboardButton,
)

BOT_TOKEN = os.getenv("BOT_TOKEN")
WEBAPP_URL = os.getenv("WEBAPP_URL", "https://dilshodsharopov05-alt.github.io/Dendy1/")
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "")
GITHUB_REPO = os.getenv("GITHUB_REPO", "dilshodsharopov05-alt/Dendy1")

if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN topilmadi! Render Environment Variables ga BOT_TOKEN qo'shing.")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

UPLOAD_DIR = "shared_roms"
DB_FILE = "shared_games.json"
os.makedirs(UPLOAD_DIR, exist_ok=True)


def load_shared_games() -> list:
    if not os.path.exists(DB_FILE):
        return []
    try:
        with open(DB_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []


def save_shared_games(games_list: list):
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(games_list, f, ensure_ascii=False, indent=2)


async def push_to_github(filename: str, raw_bytes: bytes) -> str | None:
    if not GITHUB_TOKEN:
        return None
    url = f"https://api.github.com/repos/{GITHUB_REPO}/contents/community_roms/{filename}"
    headers = {
        "Authorization": f"Bearer {GITHUB_TOKEN}",
        "Accept": "application/vnd.github+json",
    }
    payload = {
        "message": f"Add community ROM: {filename}",
        "content": base64.b64encode(raw_bytes).decode("utf-8"),
    }
    try:
        async with ClientSession() as session:
            async with session.put(url, headers=headers, json=payload) as resp:
                if resp.status in (200, 201):
                    return f"https://dilshodsharopov05-alt.github.io/Dendy1/community_roms/{filename}"
    except Exception as e:
        logging.error(f"GitHub upload xatosi: {e}")
    return None


# ================= TELEGRAM BOT =================
def get_main_reply_kb() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🕹 9999 IN 1 (To'liq menyu)", web_app=WebAppInfo(url=WEBAPP_URL))],
            [
                KeyboardButton(text="🎮 O'yinlar ro'yxati"),
                KeyboardButton(text="👥 Do'stlarni taklif qilish"),
            ],
            [KeyboardButton(text="ℹ️ Boshqaruv va Yordam")],
        ],
        resize_keyboard=True,
    )


def get_games_inline_kb() -> InlineKeyboardMarkup:
    base = WEBAPP_URL.rstrip("/") + "/"
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="📺 9999 IN 1 Kartrij menyusi", web_app=WebAppInfo(url=base))],
            [
                InlineKeyboardButton(text="🔫 Contra", web_app=WebAppInfo(url=f"{base}?game=0")),
                InlineKeyboardButton(text="🚜 Battle City", web_app=WebAppInfo(url=f"{base}?game=1")),
            ],
            [
                InlineKeyboardButton(text="🦆 DuckTales", web_app=WebAppInfo(url=f"{base}?game=2")),
                InlineKeyboardButton(text="🚙 Jackal", web_app=WebAppInfo(url=f"{base}?game=3")),
            ],
            [
                InlineKeyboardButton(text="🧱 Tetris", web_app=WebAppInfo(url=f"{base}?game=4")),
                InlineKeyboardButton(text="📦 150 IN 1 Pack", web_app=WebAppInfo(url=f"{base}?game=7")),
            ],
        ]
    )


@dp.message(CommandStart())
async def cmd_start(message: types.Message):
    await message.answer(
        f"👋 Salom, **{message.from_user.first_name}**!\n\n"
        "📺 **DENDY 9999 IN 1** o'yin zaliga xush kelibsiz!\n"
        "O'yinni ochish uchun pastdagi tugmani bosing 👇",
        reply_markup=get_main_reply_kb(),
        parse_mode="Markdown",
    )


@dp.message(F.text == "🎮 O'yinlar ro'yxati")
async def show_games_list(message: types.Message):
    await message.answer(
        "🎯 **O'yinni tanlang:**",
        reply_markup=get_games_inline_kb(),
        parse_mode="Markdown",
    )


@dp.message(F.text == "👥 Do'stlarni taklif qilish")
async def invite_friends(message: types.Message):
    bot_info = await bot.get_me()
    ref_link = f"https://t.me/{bot_info.username}?start={message.from_user.id}"
    share_kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="📤 Do'stga yuborish",
                    url=f"https://t.me/share/url?url={ref_link}&text=Afsonaviy%20Dendy%20o'yinlarini%20Telegramda%20o'yna!",
                )
            ]
        ]
    )
    await message.answer(
        f"🤝 **Do'stlaringizni taklif qiling!**\n\nHavola:\n`{ref_link}`",
        reply_markup=share_kb,
        parse_mode="Markdown",
    )


@dp.message(F.text == "ℹ️ Boshqaruv va Yordam")
async def show_help(message: types.Message):
    await message.answer(
        "📖 **Imkoniyatlar:**\n\n"
        "• **+ O'YIN** tugmasi orqali yangi `.nes` fayl yuklang — u barcha foydalanuvchilarga ko'rinadi.\n"
        "• **🌐 2P** tugmasi orqali ikki telefonda bitta ekranda birga o'ynang.\n"
        "• **⚡ CHIT** orqali cheksiz jon va Game Genie kodlarini yoqing.",
        parse_mode="Markdown",
    )


# ================= WEBAPP API =================
def cors_headers():
    return {
        "Access-Control-Allow-Origin": "*",
        "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
        "Access-Control-Allow-Headers": "Content-Type",
    }


async def handle_options(request):
    return web.Response(status=204, headers=cors_headers())


async def health_check(request):
    return web.Response(text="Dendy 9999 in 1 API ishlayapti!", headers=cors_headers())


async def api_get_games(request):
    games = load_shared_games()
    return web.json_response({"games": games}, headers=cors_headers())


async def api_upload_game(request):
    try:
        reader = await request.multipart()
        game_title = ""
        uploader_name = "O'yinchi"
        file_bytes = None
        orig_filename = "game.nes"

        while True:
            part = await reader.next()
            if part is None:
                break
            if part.name == "title":
                game_title = (await part.text()).strip().upper()
            elif part.name == "uploader":
                uploader_name = (await part.text()).strip()
            elif part.name == "rom":
                orig_filename = part.filename or "game.nes"
                file_bytes = await part.read(decode=False)

        if not file_bytes or len(file_bytes) < 16:
            return web.json_response({"ok": False, "error": "Fayl bo'sh yoki noto'g'ri!"}, status=400, headers=cors_headers())

        if len(file_bytes) > 16 * 1024 * 1024:
            return web.json_response({"ok": False, "error": "Fayl 16 MB dan katta bo'lmasligi kerak!"}, status=400, headers=cors_headers())

        if file_bytes[:4] != b"NES\x1a":
            return web.json_response({"ok": False, "error": "Faqat haqiqiy .nes fayl yuklash mumkin!"}, status=400, headers=cors_headers())

        safe_base = re.sub(r"[^a-zA-Z0-9_-]", "_", orig_filename.replace(".nes", "").replace(".NES", ""))[:24]
        unique_name = f"{safe_base}_{int(asyncio.get_event_loop().time())}.nes"
        local_path = os.path.join(UPLOAD_DIR, unique_name)

        with open(local_path, "wb") as f:
            f.write(file_bytes)

        gh_url = await push_to_github(unique_name, file_bytes)

        base_server_url = f"https://{request.host}"
        rom_url = gh_url if gh_url else f"{base_server_url}/roms/{unique_name}"

        if not game_title:
            game_title = safe_base.replace("_", " ").upper()[:20]

        games = load_shared_games()
        new_entry = {
            "name": game_title[:20],
            "rom": rom_url,
            "uploader": uploader_name[:20],
        }
        games.append(new_entry)
        save_shared_games(games)

        return web.json_response({"ok": True, "game": new_entry}, headers=cors_headers())
    except Exception as e:
        logging.error(f"Upload error: {e}")
        return web.json_response({"ok": False, "error": str(e)}, status=500, headers=cors_headers())


async def serve_rom_file(request):
    filename = os.path.basename(request.match_info["filename"])
    file_path = os.path.join(UPLOAD_DIR, filename)
    if not os.path.exists(file_path):
        return web.Response(status=404, text="ROM topilmadi", headers=cors_headers())
    return web.FileResponse(file_path, headers=cors_headers())


async def start_web_server():
    app = web.Application(client_max_size=18 * 1024 * 1024)
    app.router.add_get("/", health_check)
    app.router.add_route("OPTIONS", "/api/games", handle_options)
    app.router.add_route("OPTIONS", "/api/upload", handle_options)
    app.router.add_get("/api/games", api_get_games)
    app.router.add_post("/api/upload", api_upload_game)
    app.router.add_get("/roms/{filename}", serve_rom_file)

    runner = web.AppRunner(app)
    await runner.setup()
    port = int(os.getenv("PORT", 10000))
    site = web.TCPSite(runner, "0.0.0.0", port)
    await site.start()


async def main():
    logging.basicConfig(level=logging.INFO)
    await start_web_server()
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
