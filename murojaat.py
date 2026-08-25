from aiogram import Router, Bot, types, F
from aiogram.fsm.context import FSMContext
from config import ADMIN_ID
from keyboards import get_main_menu, get_murojaat_menu, get_admin_reply_inline
from states import MurojaatState

router = Router()

# Admin qaysi foydalanuvchiga javob berayotganini vaqtincha saqlash
admin_reply_cache = {}

# 📞 Murojaat tugmasi bosilganda
@router.message(F.text == "📞 Murojaat")
async def murojaat_start(message: types.Message, state: FSMContext):
    await state.set_state(MurojaatState.waiting_for_text)
    await message.answer(
        "⭐ Bizga savollaringiz bormi?\n\n📄 Murojaat matnini yozib yuboring.",
        reply_markup=get_murojaat_menu()
    )

# Foydalanuvchi murojaat matnini yuborganda
@router.message(MurojaatState.waiting_for_text)
async def murojaat_receive(message: types.Message, state: FSMContext, bot: Bot):
    user = message.from_user
    text = message.text
    
    # Adminga murojaatni yuborish
    admin_text = (
        f"📩 Yangi murojaat!\n\n"
        f"👤 Kimdan: {user.full_name}\n"
        f"🔗 Username: @{user.username if user.username else 'mavjud emas'}\n"
        f"🆔 ID: `{user.id}`\n\n"
        f"💬 Savol:\n{text}"
    )
    
    await bot.send_message(
        ADMIN_ID, 
        admin_text, 
        parse_mode="Markdown", 
        reply_markup=get_admin_reply_inline(user.id)
    )
    
    await state.clear()
    menu = get_main_menu(user.id, ADMIN_ID)
    await message.answer("✅ Murojaatingiz qabul qilindi.", reply_markup=menu)

# Admin "Javob berish" inline tugmasini bosganda
@router.callback_query(F.data.startswith("reply_"))
async def admin_click_reply(callback: types.CallbackQuery, state: FSMContext):
    if callback.from_user.id != ADMIN_ID:
        await callback.answer("Bu tugma faqat admin uchun!", show_alert=True)
        return
        
    target_user_id = int(callback.data.split("_")[1])
    admin_reply_cache[ADMIN_ID] = target_user_id
    
    await state.set_state(MurojaatState.waiting_for_admin_reply)
    await callback.message.answer("✍️ Javobingizni yozing:")
    await callback.answer()

# Admin javob matnini yuborganda
@router.message(MurojaatState.waiting_for_admin_reply, F.from_user.id == ADMIN_ID)
async def admin_send_reply(message: types.Message, state: FSMContext, bot: Bot):
    target_user_id = admin_reply_cache.get(ADMIN_ID)
    
    if target_user_id:
        try:
            # 1-xabar
            await bot.send_message(
                target_user_id,
                "📞 Administrator savolingizga javob berdi: ⤵️"
            )
            # 2-xabar
            await bot.send_message(
                target_user_id,
                message.text
            )
            
            # Adminga tasdiq xabari
            await message.answer("✉️ Javobingiz yetkazildi!")
        except Exception as e:
            await message.answer(f"Xatolik yuz berdi: {e}")
            
    await state.clear()
    if ADMIN_ID in admin_reply_cache:
        del admin_reply_cache[ADMIN_ID]
