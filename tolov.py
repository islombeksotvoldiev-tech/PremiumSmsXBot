import asyncio
from aiogram import Router, types, F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from database import get_payment_methods, get_payment_method_by_id, create_transaction, cancel_transaction

router = Router()

class DepositState(StatesGroup):
    waiting_for_amount = State()

# 💵 Hisobni to'ldirish tugmasi (Bazadan dinamik chiqaradi)
@router.message(F.text == "💵 Hisobni to'ldirish")
async def show_payment_methods(message: types.Message):
    methods = get_payment_methods()
    
    if not methods:
        await message.answer("⚠️ Hozirda faol to'lov tizimlari mavjud emas.")
        return

    # Bazadagi to'lov tizimlaridan tugmalar hosil qilamiz
    keyboard_buttons = []
    for pm in methods:
        pm_id, name, _, _, is_auto = pm
        type_label = "[ Avto ]" if is_auto else "[ Admin ]"
        button_text = f"{name} {type_label}"
        keyboard_buttons.append([KeyboardButton(text=button_text)])
    
    keyboard_buttons.append([KeyboardButton(text="🔙 Orqaga")])
    
    keyboard = ReplyKeyboardMarkup(keyboard=keyboard_buttons, resize_keyboard=True)
    await message.answer("💳 *Kerakli to'lov tizimini tanlang:*", parse_mode="Markdown", reply_markup=keyboard)

# Foydalanuvchi qaysi to'lov tizimini tanlaganini aniqlash va summa so'rash
@router.message(F.text & ~F.text.in_(["🔙 Orqaga", "💵 Hisobni to'ldirish"]))
async def ask_deposit_amount(message: types.Message, state: FSMContext):
    methods = get_payment_methods()
    selected_pm = None
    
    for pm in methods:
        pm_id, name, card_number, photo_url, is_auto = pm
        type_label = "[ Avto ]" if is_auto else "[ Admin ]"
        if message.text == f"{name} {type_label}":
            selected_pm = pm
            break

    if not selected_pm:
        return  # Boshqa buyruq bo'lsa, o'tkazib yuboradi

    await state.set_state(DepositState.waiting_for_amount)
    await state.update_data(
        pm_id=selected_pm[0],
        card_number=selected_pm[2],
        photo_url=selected_pm[3],
        is_auto=selected_pm[4]
    )
    
    keyboard = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="🔙 Orqaga")]],
        resize_keyboard=True
    )
    
    text = (
        "💵 *Hisobingizni qancha miqdorda to'ldirmoqchisiz ?*\n\n"
        "⏬ *Minimal miqdor: 1000 so'm*\n\n"
        "Faqat raqamlardan foydalaning. M-n: 5000"
    )
    await message.answer(text, parse_mode="Markdown", reply_markup=keyboard)

# Summa kiritilganda to'lov cheki va hisob ma'lumotlarini chiqarish
@router.message(DepositState.waiting_for_amount)
async def process_amount(message: types.Message, state: FSMContext):
    if not message.text.isdigit():
        await message.answer("⚠️ *Iltimos, faqat raqamlardan foydalaning!* M-n: 5000", parse_mode="Markdown")
        return
        
    amount = int(message.text)
    if amount < 1000:
        await message.answer("⚠️ *Minimal to'lov miqdori 1000 so'm!* Qayta kiriting:", parse_mode="Markdown")
        return

    data = await state.get_data()
    card_number = data.get('card_number')
    photo_url = data.get('photo_url') or "https://i.postimg.cc/mD79LBy7/payment-banner.jpg"
    is_auto = data.get('is_auto')

    tx_id = create_transaction(message.from_user.id, amount)
    
    status_text = "avtomatik qabul qilinadi.!" if is_auto else "admin tomonidan tekshiriladi.!"

    caption = (
        f"➡️ *To'lov karta:* `{card_number}`\n\n"
        f"💵 *Miqdori:* {amount} so'm\n"
        f"✅ *To'lov qilib bo'lganingizdan so'ng to'lov {status_text}*\n"
        f"⏰ *To'lovni kutish vaqti: 5 daqiqa*\n\n"
        f"■ *{amount} so'mdan ortiq yoki kam to'lov qilmang !*"
    )
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="❌ Bekor qilish", callback_data=f"cancel_pay_{tx_id}")]
    ])
    
    msg = await message.answer_photo(photo=photo_url, caption=caption, parse_mode="Markdown", reply_markup=keyboard)
    await state.clear()
    
    # 5 daqiqali taymer
    asyncio.create_task(auto_cancel_timer(msg.chat.id, msg.message_id, tx_id))

# Bekor qilish jarayonlari va taymer
@router.callback_query(F.data.startswith("cancel_pay_"))
async def ask_cancel_confirm(callback: types.CallbackQuery):
    tx_id = callback.data.split("_")[2]
    
    text = (
        "⚠️ *Siz rostdan ham to'lovni bekor qilmoqchimisiz !*\n\n"
        "🔔 *Siz ushbu harakat orqali to'lovni bekor qilasiz va qayta to'lov qilmoqchu bolsangiz amallarni qayta bajarasiz!*\n\n"
        "📄 *Harakatni tasdiqlaysizmi ?*"
    )
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="✅ Tasdiqlash", callback_data=f"confirm_cancel_{tx_id}"),
            InlineKeyboardButton(text="❌ Bekor qilmaslik", callback_data=f"deny_cancel_{tx_id}")
        ]
    ])
    
    await callback.message.reply(text, parse_mode="Markdown", reply_markup=keyboard)
    await callback.answer()

@router.callback_query(F.data.startswith("confirm_cancel_"))
async def process_confirm_cancel(callback: types.CallbackQuery):
    tx_id = int(callback.data.split("_")[2])
    cancel_transaction(tx_id)
    
    await callback.message.edit_text(
        "📄 Harakatni tasdiqlaysizmi ?\n■ *Holat: Tolov bekor qilindi !*", 
        parse_mode="Markdown"
    )
    
    reply_kbd = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="Ortga qaytish")]],
        resize_keyboard=True
    )
    
    await callback.message.answer(
        "⚠️ *To'lovingiz bekor qilindi to'lov qayta yaratishingiz mumkin !* /start", 
        parse_mode="Markdown", 
        reply_markup=reply_kbd
    )
    await callback.answer()

@router.callback_query(F.data.startswith("deny_cancel_"))
async def deny_cancel(callback: types.CallbackQuery):
    await callback.message.delete()
    await callback.answer("To'lov jarayoni davom etmoqda.")

async def auto_cancel_timer(chat_id: int, message_id: int, tx_id: int):
    await asyncio.sleep(300)
    cancel_transaction(tx_id)
