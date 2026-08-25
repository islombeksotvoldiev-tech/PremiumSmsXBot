from aiogram import Router, types, F
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from database import get_user_data

router = Router()

@router.message(F.text == "💵 Hisobim")
async def show_account_balance(message: types.Message):
    user_id = message.from_user.id
    
    # Bazadan foydalanuvchi ma'lumotlarini olamiz
    # (_, diamonds, balance, total_deposited)
    _, _, balance, total_deposited = get_user_data(user_id)
    
    text = (
        f"🆔 *ID raqam:* `{user_id}`\n\n"
        f"💵 *Hisobingiz:* {balance} so'm\n"
        f"✅ *Kiritgan pullaringiz:* {total_deposited} so'm"
    )
    
    # Rasmdagi 4 ta tugma (Har biri pastda alohida 2 kalonkada joylashgan)
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text="💰 Hisob To'ldirish"),
                KeyboardButton(text="🛍️ Chegirma olish")
            ],
            [
                KeyboardButton(text="⚙️ Sozlamalar"),
                KeyboardButton(text="🎫 Promo-Bonus")
            ]
        ],
        resize_keyboard=True
    )
    
    await message.answer(text, parse_mode="Markdown", reply_markup=keyboard)
