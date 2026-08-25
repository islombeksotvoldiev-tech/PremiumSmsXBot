from aiogram import Router, types, F

router = Router()

@router.message(F.text == "☎️ Qo'llab-quvvatlash")
async def qollab_quvvatlash_handler(message: types.Message):
    text = (
        "🔔 Yangiliklar: @PremiumSmsXUz\n"
        "💬 Muhokama: @PremiumSmsXChat\n"
        "👨‍💻 Admin: @mavlon1bek"
    )
    await message.answer(text)
