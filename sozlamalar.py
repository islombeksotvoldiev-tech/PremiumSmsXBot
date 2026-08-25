from aiogram import Router, types, F
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from database import get_notify_status, toggle_notify_status

router = Router()

# ⚙️ Sozlamalar tugmasi bosilganda
@router.message(F.text == "⚙️ Sozlamalar")
async def show_settings_menu(message: types.Message):
    text = (
        "⚙️ *Sozlamalar menusi*\n\n"
        "📋 Kerakli sozlamani tanlang:"
    )
    
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text="🔥 Bildirishnomalar"),
                KeyboardButton(text="⭐ Buyurtmalar")
            ],
            [
                KeyboardButton(text="🔙 Orqaga")
            ]
        ],
        resize_keyboard=True
    )
    
    await message.answer(text, parse_mode="Markdown", reply_markup=keyboard)

# 🔥 Bildirishnomalar tugmasi
@router.message(F.text == "🔥 Bildirishnomalar")
async def show_notification_status(message: types.Message):
    user_id = message.from_user.id
    status = get_notify_status(user_id)
    
    status_icon = "✅" if status else "❌"
    
    text = (
        "📋 *Bildirishnomalar*\n\n"
        "🔥 Ushbu imkoniyatni o'chirib qo'ysangiz buyurtma bajarilganda sizga bot orqali xabar yuborilmaydi."
    )
    
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=f"Holati: {status_icon}")],
            [KeyboardButton(text="🔙 Orqaga")]
        ],
        resize_keyboard=True
    )
    
    await message.answer(text, parse_mode="Markdown", reply_markup=keyboard)

# Holati: ✅ yoki Holati: ❌ bosilganda (Yoqish/O'chirish)
@router.message(F.text.startswith("Holati:"))
async def toggle_notification(message: types.Message):
    user_id = message.from_user.id
    new_status = toggle_notify_status(user_id)
    
    status_icon = "✅" if new_status else "❌"
    
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=f"Holati: {status_icon}")],
            [KeyboardButton(text="🔙 Orqaga")]
        ],
        resize_keyboard=True
    )
    
    text = (
        "📋 *Bildirishnomalar*\n\n"
        "🔥 Ushbu imkoniyatni o'chirib qo'ysangiz buyurtma bajarilganda sizga bot orqali xabar yuborilmaydi."
    )
    
    await message.answer(text, parse_mode="Markdown", reply_markup=keyboard)
