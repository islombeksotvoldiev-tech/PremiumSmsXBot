import asyncio
import logging
from threading import Thread
from flask import Flask, request, jsonify
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandStart, CommandObject
from config import BOT_TOKEN, ADMIN_ID, PORT

# Routerlar va Bazani import qilish
import murojaat
import qollabquvvatlash
import referal
import hisob
import promo
import chegirma
import sozlamalar
import tolov
import buyurtmalar
import hamkorlik
import smmxizmatlar  # SMM Xizmatlar moduli
import nomerolish   # Nomer olish moduli
from database import init_db, add_user, add_referral, get_user_data, get_user_by_api_key

app = Flask(__name__)

@app.route('/')
def home():
    return "Bot muvaffaqiyatli ishlayapti!"

# Standart SMM v2 JSON API Endpoint
@app.route('/api/v2', methods=['GET', 'POST'])
def smm_api_v2():
    key = request.values.get("key") or request.values.get("api_key")
    action = request.values.get("action")
    
    user = get_user_by_api_key(key) if key else None
    
    if not user:
        return jsonify({"error": "Incorrect API key"}), 400

    if action == "balance":
        return jsonify({"balance": str(user[1]), "currency": "UZS"})

    elif action == "services":
        services_list = [
            {"service": 101, "name": "Telegram Obunachi", "category": "SMM", "rate": "5000", "min": "100", "max": "50000"},
            {"service": 102, "name": "Instagram Obunachi", "category": "SMM", "rate": "12000", "min": "500", "max": "100000"}
        ]
        return jsonify(services_list)

    elif action == "add":
        service_id = request.values.get("service")
        link = request.values.get("link")
        quantity = request.values.get("quantity")

        if not service_id or not link or not quantity:
            return jsonify({"error": "Invalid order parameters"}), 400

        return jsonify({"order": 1001})

    elif action == "status":
        order_id = request.values.get("order")
        return jsonify({"charge": "5000", "start_count": "0", "status": "Completed", "remains": "0", "currency": "UZS"})

    return jsonify({"error": "Invalid action"}), 400

def run_flask():
    app.run(host='0.0.0.0', port=PORT)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# Routerlarni ulaymiz
dp.include_router(smmxizmatlar.router) # Yangi SMM xizmatlar routeri
dp.include_router(nomerolish.router)    # Yangi Nomer olish routeri
dp.include_router(murojaat.router)
dp.include_router(qollabquvvatlash.router)
dp.include_router(referal.router)
dp.include_router(hisob.router)
dp.include_router(promo.router)
dp.include_router(chegirma.router)
dp.include_router(sozlamalar.router)
dp.include_router(tolov.router)
dp.include_router(buyurtmalar.router)
dp.include_router(hamkorlik.router)

# /start komandasi (Referal tizimi bilan)
@dp.message(CommandStart())
async def start_cmd(message: types.Message, command: CommandObject):
    user = message.from_user
    add_user(user.id, user.full_name)
    
    # Referal havola orqali kirganini tekshirish
    args = command.args
    if args and args.startswith("client_"):
        try:
            referrer_id = int(args.split("_")[1])
            if referrer_id != user.id:
                add_referral(referrer_id)
                
                # Taklif qilgan foydalanuvchiga xabar yuborish
                ref_count, _, _, _ = get_user_data(referrer_id)
                await bot.send_message(
                    referrer_id, 
                    f"🎉 Sizning referal havolangiz orqali [{user.full_name}](tg://user?id={user.id}) botga qo'shildi!\n"
                    f"💰 Hisobingizga 200 so'm va 2 💎 berildi.",
                    parse_mode="Markdown"
                )
                
                # Agar har 10 ta foydalanuvchi bo'lganda alohida xabar
                if ref_count > 0 and ref_count % 10 == 0:
                    await bot.send_message(
                        referrer_id,
                        f"🔥 Tabriklaymiz! Siz jami *{ref_count}* ta foydalanuvchi taklif qildingiz!",
                        parse_mode="Markdown"
                    )
        except Exception:
            pass

async def main():
    logging.basicConfig(level=logging.INFO)
    init_db()  # Render PostgreSQL bazasini va jadvallarni yaratish
    Thread(target=run_flask, daemon=True).start()
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
