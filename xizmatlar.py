from aiogram import Router, F, types
from config import SITE_SERVICES_URL

router = Router()

@router.message(F.text == "🛍 Xizmatlar")
async def show_services_menu(message: types.Message):
    kb = types.InlineKeyboardMarkup(inline_keyboard=[
        [
            types.InlineKeyboardButton(text="🔵 Telegram", callback_data="category_telegram"),
            types.InlineKeyboardButton(text="🟣 Instagram", callback_data="category_instagram")
        ],
        [
            types.InlineKeyboardButton(text="⚫ TikTok", callback_data="category_tiktok"),
            types.InlineKeyboardButton(text="🔴 YouTube", callback_data="category_youtube")
        ],
        [
            types.InlineKeyboardButton(text="⭐ Telegram [Stars-Premium-Gift]", callback_data="category_tg_special")
        ],
        [
            types.InlineKeyboardButton(text="🔍 Qidirish", callback_data="search_service"),
            types.InlineKeyboardButton(
                text="🛒 Barcha xizmatlar ↗", 
                web_app=types.WebAppInfo(url=SITE_SERVICES_URL)
            )
        ]
    ])
    
    text = (
        "✅ **Xizmatlarimizni tanlaganingizdan xursandmiz!**\n"
        "👇 Ijtimoiy tarmoqlardan birini tanlang."
    )
    await message.answer(text, reply_markup=kb, parse_mode="Markdown")

@router.callback_query(F.data.startswith("category_"))
async def process_category(call: types.CallbackQuery):
    await call.answer("Ushbu bo'lim tez orada ishga tushadi!", show_alert=True)

@router.callback_query(F.data == "search_service")
async def process_search(call: types.CallbackQuery):
    await call.answer("Qidiruv bo'limi tez orada qo'shiladi!", show_alert=True)
