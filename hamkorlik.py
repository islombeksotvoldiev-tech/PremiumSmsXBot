from aiogram import Router, types, F
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from database import get_or_create_api_key, regenerate_api_key, get_setting_value
from config import SITE_MANUAL_URL

router = Router()

@router.message(F.text == "🤝 Hamkorlik")
async def show_hamkorlik_menu(message: types.Message):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔥 SMM Panel", callback_data="hamkorlik_smm")]
    ])
    
    text = (
        "🤝 *Hamkorlik dasturi*\n\n"
        "📋 *Kerakli bo'limni tanlang:*"
    )
    await message.answer(text, parse_mode="Markdown", reply_markup=keyboard)

@router.callback_query(F.data == "hamkorlik_smm")
async def show_smm_panel(callback: types.CallbackQuery):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🔑 API Kalit", callback_data="smm_api_key"),
            InlineKeyboardButton(text="💼 Qo'llanmalar", web_app=types.WebAppInfo(url=SITE_MANUAL_URL))
        ],
        [InlineKeyboardButton(text="🔙 Orqaga", callback_data="back_to_hamkorlik")]
    ])
    
    text = (
        "🔥 *SMM Panel - tizimi*\n\n"
        "📋 *Ushbu tizim orqali siz SMM xizmatlariga API orqali buyurtma qilishingiz mumkin*"
    )
    await callback.message.edit_text(text, parse_mode="Markdown", reply_markup=keyboard)
    await callback.answer()

@router.callback_query(F.data.in_(["smm_api_key", "regenerate_api"]))
async def show_api_key(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    
    if callback.data == "regenerate_api":
        api_key = regenerate_api_key(user_id)
    else:
        api_key = get_or_create_api_key(user_id)

    api_url = get_setting_value("api_base_url", "https://premiumsmsx.uz/api/v2")

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔙 Orqaga", callback_data="hamkorlik_smm")],
        [InlineKeyboardButton(text="🔄 APIni yangilash", callback_data="regenerate_api")]
    ])

    text = (
        f"📌 *Sizning API Manzilingiz 📍:*\n`{api_url}`\n\n"
        f"📋 *Sizning API kalitingiz 📍:*\n`{api_key}`"
    )
    
    await callback.message.edit_text(text, parse_mode="Markdown", reply_markup=keyboard)
    await callback.answer()

@router.callback_query(F.data == "back_to_hamkorlik")
async def back_to_hamkorlik(callback: types.CallbackQuery):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔥 SMM Panel", callback_data="hamkorlik_smm")]
    ])
    text = (
        "🤝 *Hamkorlik dasturi*\n\n"
        "📋 *Kerakli bo'limni tanlang:*"
    )
    await callback.message.edit_text(text, parse_mode="Markdown", reply_markup=keyboard)
    await callback.answer()
