import asyncio
import os
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import (
    Message,
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    WebAppInfo,
)

BOT_TOKEN = os.getenv("BOT_TOKEN", "BOT_TOKENINGIZNI_SHU_YERGA_QOYING")
CHANNELS = ["@birinchi_kanal", "@ikkinchi_kanal"]  # Yoki -100... ID lar
WEB_APP_URL = "https://lancelot-coin1.vercel.app"

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


async def is_subscribed(user_id: int) -> list[str]:
    not_joined = []
    for ch in CHANNELS:
        try:
            member = await bot.get_chat_member(chat_id=ch, user_id=user_id)
            if member.status in ("left", "kicked"):
                not_joined.append(ch)
        except Exception:
            not_joined.append(ch)
    return not_joined


def build_subscribe_keyboard(not_joined: list[str]) -> InlineKeyboardMarkup:
    rows = []
    for idx, ch in enumerate(not_joined, start=1):
        clean = ch.lstrip("@")
        url = f"https://t.me/{clean}"
        rows.append([InlineKeyboardButton(text=f"📢 {idx}-kanalga obuna bo‘lish", url=url)])
    rows.append([InlineKeyboardButton(text="✅ Obunani tekshirish", callback_data="check_sub")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def build_game_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🎮 Lancelot Coin o‘ynash", web_app=WebAppInfo(url=WEB_APP_URL))]
        ]
    )


@dp.message(CommandStart())
async def cmd_start(message: Message):
    not_joined = await is_subscribed(message.from_user.id)
    if not_joined:
        await message.answer(
            "O‘yinga kirish uchun quyidagi kanallarga obuna bo‘ling:",
            reply_markup=build_subscribe_keyboard(not_joined),
        )
    else:
        await message.answer(
            "Obuna tasdiqlandi! O‘yinni boshlashingiz mumkin:",
            reply_markup=build_game_keyboard(),
        )


@dp.callback_query(F.data == "check_sub")
async def cb_check_sub(callback: CallbackQuery):
    not_joined = await is_subscribed(callback.from_user.id)
    if not_joined:
        await callback.answer("Hali barcha kanallarga obuna bo‘lmadingiz!", show_alert=True)
        await callback.message.edit_text(
            "Quyidagi kanallarga obuna bo‘lib, qayta tekshiring:",
            reply_markup=build_subscribe_keyboard(not_joined),
        )
    else:
        await callback.answer("Obuna tasdiqlandi!", show_alert=False)
        await callback.message.edit_text(
            "Tabriklaymiz! O‘yinni ochish uchun pastdagi tugmani bosing:",
            reply_markup=build_game_keyboard(),
        )


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
