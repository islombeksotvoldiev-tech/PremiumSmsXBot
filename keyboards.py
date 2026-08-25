from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

def get_main_menu(user_id: int, admin_id: int) -> ReplyKeyboardMarkup:
    keyboard = [
        [KeyboardButton(text="🛍️ Xizmatlar"), KeyboardButton(text="📲 Nomer olish")],
        [KeyboardButton(text="🛒 Buyurtmalarim"), KeyboardButton(text="🗣️ Referal Konkurs")],
        [KeyboardButton(text="💵 Hisobim"), KeyboardButton(text="💰 Hisob To'ldirish")],
        [KeyboardButton(text="📞 Murojaat"), KeyboardButton(text="☎️ Qo'llab-quvvatlash")],
        [KeyboardButton(text="🤝 Hamkorlik")]
    ]
    
    # Telegram ID orqali Adminni aniqlash va tugmani ulash
    if user_id == admin_id:
        keyboard.append([KeyboardButton(text="👨‍💻 Admin Panel")])
        
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)
