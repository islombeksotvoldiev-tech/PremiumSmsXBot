from aiogram import Router, types, F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from database import use_promocode

router = Router()

class PromoState(StatesGroup):
    waiting_for_code = State()

# 🎟️ Promo-Bonus tugmasi bosilganda
@router.message(F.text == "🎫 Promo-Bonus")
async def promo_start(message: types.Message, state: FSMContext):
    await state.set_state(PromoState.waiting_for_code)
    
    keyboard = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="🔙 Orqaga")]],
        resize_keyboard=True
    )
    
    await message.answer("🎟️ Promo kodni kiriting:", reply_markup=keyboard)

# Orqaga tugmasi bosilsa FSM tozalash
@router.message(PromoState.waiting_for_code, F.text == "🔙 Orqaga")
async def promo_back(message: types.Message, state: FSMContext):
    await state.clear()
    from hisob import show_account_balance
    await show_account_balance(message)

# Promokod matni kiritilganda
@router.message(PromoState.waiting_for_code)
async def process_promo(message: types.Message, state: FSMContext):
    user_code = message.text.strip()
    user_id = message.from_user.id
    
    success, result = use_promocode(user_id, user_code)
    
    if success:
        await state.clear()
        keyboard = ReplyKeyboardMarkup(
            keyboard=[[KeyboardButton(text="🔙 Orqaga")]],
            resize_keyboard=True
        )
        await message.answer(
            f"🎉 Tabriklaymiz! Promokod muvaffaqiyatli faollashtirildi.\n"
            f"💰 Hisobingizga *{result} so'm* qo'shildi!",
            parse_mode="Markdown",
            reply_markup=keyboard
        )
    else:
        # Xato bo'lsa rasmdagidek javob
        await message.answer("⛔ Noto'g'ri yoki muddati tugagan promokod.")
