from aiogram import Router, types, F
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton
from database import get_discount_settings, buy_discount_subscription, get_user_data

router = Router()

# 🛍️ Chegirma olish tugmasi bosilganda
@router.message(F.text == "🛍️ Chegirma olish")
async def show_discount_info(message: types.Message):
    price, percent, days = get_discount_settings()
    formatted_price = f"{price:,}".replace(",", " ")
    
    text = (
        f"📋 *Quyidagilardan birini tanlang:*\n\n"
        f"👁 : 1\n"
        f"⭐ *Chegirma:* -{percent} %\n"
        f"💵 *Narxi:* {formatted_price} so'm\n"
        f"📅 *Muddati:* {days} kun\n"
        f"--------------------"
    )
    
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="1")],
            [KeyboardButton(text="🔙 Orqaga")]
        ],
        resize_keyboard=True
    )
    
    await message.answer(text, parse_mode="Markdown", reply_markup=keyboard)

# 1 tugmasi bosilganda
@router.message(F.text == "1")
async def show_discount_detail(message: types.Message):
    price, percent, days = get_discount_settings()
    formatted_price = f"{price:,}".replace(",", " ")
    
    text = (
        f"📋 *Quyidagilar bilan tanishing:*\n\n"
        f"⭐ *Chegirma:* -{percent} %\n"
        f"💵 *Narxi:* {formatted_price} so'm\n"
        f"📅 *Muddati:* {days} kun\n\n"
        f"_Bu chegirma paketni sotib olsangiz {days} kun davomida botdagi barcha xizmatlar uchun {percent}% chegirma bilan foydalanasiz_"
    )
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Obuna bo'lish", callback_data="buy_discount_confirm")],
        [InlineKeyboardButton(text="➡️ Orqaga", callback_data="back_to_discount_list")]
    ])
    
    await message.answer(text, parse_mode="Markdown", reply_markup=keyboard)

# ✅ Obuna bo'lish bosilganda (Tasdiqlash oynasi)
@router.callback_query(F.data == "buy_discount_confirm")
async def confirm_purchase_menu(callback: types.CallbackQuery):
    price, percent, days = get_discount_settings()
    formatted_price = f"{price:,}".replace(",", " ")
    
    text = f"Siz haqiqatan ham *{formatted_price} so'm* evaziga *{days} kunlik {percent}% chegirmali* obunani sotib olmoqchimisiz?"
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="✅ Tasdiqlash", callback_data="buy_discount_final"),
            InlineKeyboardButton(text="❌ Bekor qilish", callback_data="back_to_discount_list")
        ]
    ])
    
    await callback.message.edit_text(text, parse_mode="Markdown", reply_markup=keyboard)

# ✅ Tasdiqlanganidan so'ng xaridni amalga oshirish
@router.callback_query(F.data == "buy_discount_final")
async def process_buy_discount(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    success, reason = buy_discount_subscription(user_id)
    
    if not success and reason == "not_enough_money":
        # Rasmdagidek qalqib chiquvchi (Alert) xabar
        await callback.answer("⚠️ Mablag' yetarli emas", show_alert=True)
    else:
        await callback.answer("🎉 Chegirma obunasi muvaffaqiyatli xarid qilindi!", show_alert=True)
        await callback.message.edit_text("✅ *Tabriklaymiz!* Siz chegirmali obunani muvaffaqiyatli faollashtirdingiz.", parse_mode="Markdown")

# Inline Orqaga tugmasi
@router.callback_query(F.data == "back_to_discount_list")
async def back_to_discount_list(callback: types.CallbackQuery):
    await callback.message.delete()
    await show_discount_info(callback.message)
