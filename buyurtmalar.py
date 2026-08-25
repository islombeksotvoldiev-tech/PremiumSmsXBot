from aiogram import Router, types, F
from database import get_user_orders

router = Router()

@router.message(F.text == "🛒 Buyurtmalarim")
async def show_user_orders(message: types.Message):
    orders = get_user_orders(message.from_user.id)
    
    # Agar hech qanday buyurtma bo'lmasa:
    if not orders:
        await message.answer("⚠️ Xechqanday xizmatlar mavjud emas")
        return

    # Buyurtmalar mavjud bo'lsa ro'yxatni shakllantirish:
    response_text = "🛍 *Sizning buyurtmalaringiz:* \n\n"
    
    for order in orders:
        category, service_name, smm_order_id, phone_number, sms_code, status = order
        
        # Holat emojilari
        if status == 'bajarilgan':
            status_icon = "✅ Bajarilgan"
        elif status == 'bekor qilingan':
            status_icon = "❌ Bekor qilingan"
        else:
            status_icon = "⏳ Kutilmoqda"

        # SMM bo'lsa: ID raqami ko'rsatiladi
        if category == 'smm':
            response_text += (
                f"🔹 *Xizmat:* {service_name}\n"
                f"🆔 *ID:* `{smm_order_id}`\n"
                f"📊 *Holat:* {status_icon}\n"
                f"-----------------------------\n"
            )
            
        # SMS (Nomer) bo'lsa: Nomer va kelgan kod ko'rsatiladi
        elif category == 'sms':
            code_text = f"`{sms_code}`" if sms_code else "Kutilmoqda..."
            response_text += (
                f"📱 *Nomer:* `{phone_number}`\n"
                f"📩 *Kod:* {code_text}\n"
                f"📊 *Holat:* {status_icon}\n"
                f"-----------------------------\n"
            )
            
        # TG Premium / Stars / Gift bo'lsa (ID siz):
        else:
            response_text += (
                f"⭐ *Xizmat:* {service_name}\n"
                f"📊 *Holat:* {status_icon}\n"
                f"-----------------------------\n"
            )

    await message.answer(response_text, parse_mode="Markdown")
