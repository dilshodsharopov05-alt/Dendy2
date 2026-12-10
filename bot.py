import asyncio
import logging
import os
from aiohttp import web
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandStart
from aiogram.types import (
    WebAppInfo,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    ReplyKeyboardMarkup,
    KeyboardButton,
)

# Token kodda saqlanmaydi — Render Environment Variables dan olinadi
BOT_TOKEN = os.getenv("BOT_TOKEN")
WEBAPP_URL = os.getenv("WEBAPP_URL", "https://dilshodsharopov05-alt.github.io/Dendy1/")

if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN topilmadi! Render Environment Variables ga BOT_TOKEN qo'shing.")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


# 1. Pastki doimiy menyu (Reply Keyboard)
def get_main_reply_kb() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(
                    text="🕹 9999 IN 1 (To'liq menyu)",
                    web_app=WebAppInfo(url=WEBAPP_URL),
                )
            ],
            [
                KeyboardButton(text="🎮 O'yinlar ro'yxati"),
                KeyboardButton(text="👥 Do'stlarni taklif qilish"),
            ],
            [
                KeyboardButton(text="ℹ️ Boshqaruv va Yordam"),
            ],
        ],
        resize_keyboard=True,
    )


# 2. Xabar ostidagi alohida o'yin tugmalari (Inline Keyboard)
def get_games_inline_kb() -> InlineKeyboardMarkup:
    base = WEBAPP_URL.rstrip("/") + "/"
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="📺 9999 IN 1 Kartrij menyusi",
                    web_app=WebAppInfo(url=base),
                )
            ],
            [
                InlineKeyboardButton(
                    text="🔫 Contra",
                    web_app=WebAppInfo(url=f"{base}?game=0"),
                ),
                InlineKeyboardButton(
                    text="🚜 Battle City (Tank)",
                    web_app=WebAppInfo(url=f"{base}?game=1"),
                ),
            ],
            [
                InlineKeyboardButton(
                    text="🦆 DuckTales",
                    web_app=WebAppInfo(url=f"{base}?game=2"),
                ),
                InlineKeyboardButton(
                    text="🚙 Jackal",
                    web_app=WebAppInfo(url=f"{base}?game=3"),
                ),
            ],
            [
                InlineKeyboardButton(
                    text="🧱 Tetris",
                    web_app=WebAppInfo(url=f"{base}?game=4"),
                ),
                InlineKeyboardButton(
                    text="🔥 Super Contra",
                    web_app=WebAppInfo(url=f"{base}?game=5"),
                ),
            ],
            [
                InlineKeyboardButton(
                    text="📦 150 in 1 Pack",
                    web_app=WebAppInfo(url=f"{base}?game=6"),
                ),
                InlineKeyboardButton(
                    text="📦 350 in 1 Pack",
                    web_app=WebAppInfo(url=f"{base}?game=7"),
                ),
            ],
        ]
    )


@dp.message(CommandStart())
async def cmd_start(message: types.Message):
    await message.answer(
        f"👋 Salom, **{message.from_user.first_name}**!\n\n"
        "📺 **DENDY 9999 IN 1** o'yin zaliga xush kelibsiz!\n"
        "Pastdagi tugma orqali afsonaviy kartrij menyusini ochishingiz yoki "
        "**🎮 O'yinlar ro'yxati** bo'limidan istalgan o'yinni darhol ishga tushirishingiz mumkin 👇",
        reply_markup=get_main_reply_kb(),
        parse_mode="Markdown",
    )


@dp.message(F.text == "🎮 O'yinlar ro'yxati")
async def show_games_list(message: types.Message):
    await message.answer(
        "🎯 **O'yinni tanlang:**\n\n"
        "Kerakli tugmani bossangiz, o'yin to'g'ridan-to'g'ri ishga tushadi:",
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
        "🤝 **Do'stlaringizni ham Dendy olamiga taklif qiling!**\n\n"
        f"Sizning taklif havolangiz:\n`{ref_link}`",
        reply_markup=share_kb,
        parse_mode="Markdown",
    )


@dp.message(F.text == "ℹ️ Boshqaruv va Yordam")
async def show_help(message: types.Message):
    await message.answer(
        "📖 **Qanday o'ynaladi?**\n\n"
        "• **9999 IN 1** tugmasini bossangiz, asl Dendy kartrij menyusi ochiladi.\n"
        "• **▲ / ▼** tugmalari orqali o'yin tanlanadi, **START** bilan boshlanadi.\n"
        "• **🎮 O'yinlar ro'yxati** orqali kerakli o'yinni menyusiz darhol ochishingiz mumkin.\n"
        "• O'yin ichida yuqori o'ng burchakdagi **RESET** tugmasi menyuga qaytaradi.\n"
        "• O'yinni saqlash uchun pastki paneldagi **Save / Load** belgisidan foydalaning.",
        parse_mode="Markdown",
    )


# Render Web Service portini ochiq ushlab turish uchun kichik server
async def health_check(request):
    return web.Response(text="Dendy Bot ishlayapti!")


async def start_web_server():
    app = web.Application()
    app.router.add_get("/", health_check)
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
