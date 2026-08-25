from aiogram import Router, types, F
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from datetime import datetime
import pytz
from database import get_user_data, get_top_referrals

router = Router()

def get_tashkent_time():
    tz = pytz.timezone('Asia/Tashkent')
    return datetime.now(tz).strftime('%d.%m.%Y || %H:%M')

# 🗣️ Referal Konkurs tugmasi bosilganda
@router.message(F.text == "🗣️ Referal Konkurs")
async def referal_main_menu(message: types.Message):
    user_id = message.from_user.id
    bot_info = await message.bot.get_me()
    ref_link = f"https://t.me/{bot_info.username}?start=client_{user_id}"
    
    caption = (
        f"Sizning referal havolangiz:\n\n"
        f"{ref_link}\n\n"
        f"💸 Sizga har bir taklif qilgan referalingiz uchun 200 so'm beriladi.\n\n"
        f"👤 ID raqam: `{user_id}`"
    )
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="♻️ Ulashish (Oddiy)", switch_inline_query=f"\nBotga kiring: {ref_link}")],
        [InlineKeyboardButton(text="🏆 TOP foydalanuvchilar", callback_data="top_referrals")],
        [InlineKeyboardButton(text="💎 Haftalik referal", callback_data="weekly_referral")]
    ])
    
    # Ishonchli rasm URL yoki ID joylaysiz
    photo_url = "https://picsum.photos/800/800" 
    await message.answer_photo(photo=photo_url, caption=caption, parse_mode="Markdown", reply_markup=keyboard)

# 🏆 TOP foydalanuvchilar inline tugmasi
@router.callback_query(F.data == "top_referrals")
async def show_top_referrals(callback: types.CallbackQuery):
    top_users = get_top_referrals(by_diamonds=False)
    
    if not top_users:
        text = "🏆 TOP 10 referal foydalanuvchilar:\n\nHozircha hech kim odam taklif qilmadi."
    else:
        text = "🏆 TOP 10 referal foydalanuvchilar:\n\n"
        for idx, (name, count) in enumerate(top_users, start=1):
            text += f"{idx}) {name} ➡️ {count} ta\n"
            
    text += f"\n⏱ *Oxirgi yangilanish:* {get_tashkent_time()}"
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="♻️ Malumotlarni Yangilash", callback_data="refresh_top_referrals")],
        [InlineKeyboardButton(text="🔙 Orqaga", callback_data="back_to_ref_menu")]
    ])
    
    await callback.message.edit_caption(caption=text, parse_mode="Markdown", reply_markup=keyboard)

# 💎 Haftalik referal inline tugmasi
@router.callback_query(F.data == "weekly_referral")
async def weekly_referral_menu(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    bot_info = await callback.bot.get_me()
    ref_link = f"https://t.me/{bot_info.username}?start=client_{user_id}"
    
    _, diamonds, _ = get_user_data(user_id)
    
    caption = (
        f"Haftalik referal konkursi! Ushbu konkursda siz ham ishtirok etyapsiz. "
        f"Shartlar esa juda oddiy. Shunchaki sizga berilgan referal havolani do'stlaringizga tarqatib referal to'plang "
        f"va haftalik referal uchun olmos yig'ing.\n"
        f"Har bir referal uchun 2 💎 beriladi!\n"
        f"Hafta oxirida eng ko'p olmos yig'gan foydalanuvchilarimizga pul mukofotlari beriladi!\n\n"
        f"🗣 Haftalik referal: {diamonds} 💎\n\n"
        f"Sizning referal havolangiz:\n{ref_link}"
    )
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🏆 TOP foydalanuvchilar", callback_data="top_weekly_diamonds")],
        [InlineKeyboardButton(text="🔙 Orqaga", callback_data="back_to_ref_menu")]
    ])
    
    photo_url = "https://picsum.photos/800/800"
    await callback.message.edit_caption(caption=caption, parse_mode="Markdown", reply_markup=keyboard)

# 💎 Haftalik top foydalanuvchilar
@router.callback_query(F.data == "top_weekly_diamonds")
async def show_top_weekly(callback: types.CallbackQuery):
    top_users = get_top_referrals(by_diamonds=True)
    
    if not top_users:
        text = "🏆 TOP 10 referal foydalanuvchilar:\n\nHozircha hech kim olmos yig'madi."
    else:
        text = "🏆 TOP 10 referal foydalanuvchilar:\n\n"
        for idx, (name, count) in enumerate(top_users, start=1):
            text += f"{idx}) {name} ➡️ 💎 {count} ball\n"
            
    text += f"\n⏱ *Oxirgi yangilanish:* {get_tashkent_time()}"
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="♻️ Malumotlarni Yangilash", callback_data="refresh_top_weekly")],
        [InlineKeyboardButton(text="🔙 Orqaga", callback_data="weekly_referral")]
    ])
    
    await callback.message.edit_caption(caption=text, parse_mode="Markdown", reply_markup=keyboard)

# Yangilash tugmalari
@router.callback_query(F.data == "refresh_top_referrals")
async def refresh_top_ref(callback: types.CallbackQuery):
    await show_top_referrals(callback)
    await callback.answer("Ma'lumotlar yangilandi!")

@router.callback_query(F.data == "refresh_top_weekly")
async def refresh_top_week(callback: types.CallbackQuery):
    await show_top_weekly(callback)
    await callback.answer("Ma'lumotlar yangilandi!")

# Orqaga qaytish
@router.callback_query(F.data == "back_to_ref_menu")
async def back_to_ref_menu(callback: types.CallbackQuery):
    await callback.message.delete()
    await referal_main_menu(callback.message)
