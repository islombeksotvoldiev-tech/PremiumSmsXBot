import aiohttp
from aiogram import Router, F, types
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from config import SITE_SERVICES_URL, TOPSMM_API_KEY, TOPSMM_API_URL

router = Router()

class SMMStates(StatesGroup):
    waiting_for_search = State()
    waiting_for_link = State()
    waiting_for_quantity = State()

# Topsmm.uz dan xizmatlarni olish funksiyasi
async def fetch_topsmm_services():
    async with aiohttp.ClientSession() as session:
        payload = {"key": TOPSMM_API_KEY, "action": "services"}
        try:
            async with session.post(TOPSMM_API_URL, data=payload) as resp:
                data = await resp.json()
                if isinstance(data, list):
                    return data
                return []
        except Exception:
            return []

@router.message(F.text == "🛍 Xizmatlar")
async def show_smm_categories(message: types.Message):
    services = await fetch_topsmm_services()
    if not services:
        await message.answer("❌ Xizmatlar ro'yxatini yuklashda xatolik yuz berdi. Keyinroq urinib ko'ring.")
        return

    # API dan kelayotgan kategoriyalarni ajratib olish
    categories = list(set(item.get("category", "Boshqa") for item in services))
    
    buttons = []
    # 2 tadan qilib taxlash
    row = []
    for cat in categories[:10]: # Boshlang'ich 10 ta kategoriya
        row.append(types.InlineKeyboardButton(text=f"📁 {cat}", callback_data=f"smmcat_{cat[:20]}"))
        if len(row) == 2:
            buttons.append(row)
            row = []
    if row:
        buttons.append(row)

    buttons.append([
        types.InlineKeyboardButton(text="🔍 Qidirish", callback_data="smm_search_id"),
        types.InlineKeyboardButton(text="🛒 Barcha xizmatlar ↗", web_app=types.WebAppInfo(url=SITE_SERVICES_URL))
    ])

    kb = types.InlineKeyboardMarkup(inline_keyboard=buttons)
    await message.answer("✅ **Xizmatlarimizni tanlaganingizdan xursandmiz!**\n👇 Kategoriyalardan birini tanlang:", reply_markup=kb, parse_mode="Markdown")

@router.callback_query(F.data.startswith("smmcat_"))
async def show_category_services(call: types.CallbackQuery):
    cat_name = call.data.replace("smmcat_", "")
    services = await fetch_topsmm_services()
    
    filtered = [s for s in services if s.get("category", "").startswith(cat_name)]
    
    buttons = []
    for item in filtered[:15]:
        # Xizmat ID sini 3 xonalik qilib shakllantirish
        custom_id = (int(item.get("service", 100)) % 900) + 100
        name = item.get("name")
        rate = item.get("rate")
        
        buttons.append([types.InlineKeyboardButton(
            text=f"[{custom_id}] {name} - {rate} UZS", 
            callback_data=f"smmorder_{item.get('service')}"
        )])

    buttons.append([types.InlineKeyboardButton(text="🔙 Orqaga", callback_data="smm_back_main")])
    kb = types.InlineKeyboardMarkup(inline_keyboard=buttons)
    await call.message.edit_text(f"📁 **{cat_name}** bo'limidagi xizmatlar:", reply_markup=kb, parse_mode="Markdown")

# 🔍 ID orqali qidiruv
@router.callback_query(F.data == "smm_search_id")
async def start_smm_search(call: types.CallbackQuery, state: FSMContext):
    await state.set_state(SMMStates.waiting_for_search)
    await call.message.answer("🔍 Kerakli xizmatning **3 xonali ID raqamini** kiriting (masalan: 286, 846, 527):", parse_mode="Markdown")

@router.message(SMMStates.waiting_for_search)
async def process_smm_search(message: types.Message, state: FSMContext):
    search_id = message.text.strip()
    if not search_id.isdigit():
        await message.answer("⚠️ Iltimos, faqat raqam kiriting!")
        return

    services = await fetch_topsmm_services()
    found_service = None

    for item in services:
        custom_id = (int(item.get("service", 100)) % 900) + 100
        if str(custom_id) == search_id or str(item.get("service")) == search_id:
            found_service = item
            break

    if not found_service:
        await message.answer("❌ Ushbu ID bo'yicha hech qanday xizmat topilmadi.")
        await state.clear()
        return

    custom_id = (int(found_service.get("service", 100)) % 900) + 100
    caption = (
        f"📌 **Xizmat:** {found_service.get('name')}\n"
        f"🆔 **ID:** {custom_id}\n"
        f"💰 **Narxi (1000 ta):** {found_service.get('rate')} UZS\n"
        f"📉 **Min/Maks:** {found_service.get('min')} / {found_service.get('max')}\n\n"
        f"🔗 Buyurtma berish uchun **Havola (Link)** kiriting:"
    )

    await state.update_data(selected_service=found_service)
    await state.set_state(SMMStates.waiting_for_link)
    await message.answer(caption, parse_mode="Markdown")

@router.message(SMMStates.waiting_for_link)
async def process_smm_link(message: types.Message, state: FSMContext):
    link = message.text.strip()
    if not (link.startswith("http://") or link.startswith("https://") or link.startswith("@")):
        await message.answer("⚠️ To'g'ri havola kiriting (masalan: https://t.me/kanal_nomi yoki @kanal_nomi):")
        return

    await state.update_data(order_link=link)
    await state.set_state(SMMStates.waiting_for_quantity)
    await message.answer("🔢 Qancha miqdorda buyurtma qilmoqchisiz (sonini kiriting):")

@router.message(SMMStates.waiting_for_quantity)
async def process_smm_quantity(message: types.Message, state: FSMContext):
    qty = message.text.strip()
    if not qty.isdigit():
        await message.answer("⚠️ Faqat son kiriting!")
        return

    data = await state.get_data()
    service = data.get("selected_service")
    link = data.get("order_link")

    kb = types.InlineKeyboardMarkup(inline_keyboard=[
        [types.InlineKeyboardButton(text="✅ Tasdiqlash", callback_data="confirm_smm_order")],
        [types.InlineKeyboardButton(text="❌ Bekor qilish", callback_data="cancel_smm_order")]
    ])

    await message.answer(
        f"🛒 **Buyurtmangizni tasdiqlang:**\n\n"
        f"📌 **Xizmat:** {service.get('name')}\n"
        f"🔗 **Havola:** {link}\n"
        f"🔢 **Miqdor:** {qty} ta\n",
        reply_markup=kb,
        parse_mode="Markdown"
    )

@router.callback_query(F.data == "smm_back_main")
async def back_to_smm_main(call: types.CallbackQuery):
    await show_smm_categories(call.message)
    await call.message.delete()
