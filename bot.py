import asyncio
import os
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import Message
from groq import Groq
from aiohttp import web

TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN")
GROQ_API_KEY = os.environ.get("GROQ_API_KEY")

bot = Bot(token=TELEGRAM_TOKEN)
dp = Dispatcher()
client = Groq(api_key=GROQ_API_KEY)

async def get_correction(user_text):
    prompt = f"""
    أنت أستاذ لغة فرنسية. الطالب كتب: "{user_text}"
    صحح الجملة بالعربية باختصار، ثم اكتب الجملة الصحيحة بالفرنسية.
    إذا كانت صحيحة، قل "ممتاز!" واطرح سؤالاً بسيطاً بالفرنسية.
    """
    response = await asyncio.to_thread(
        client.chat.completions.create,
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
        max_tokens=150
    )
    return response.choices[0].message.content

@dp.message(CommandStart())
async def start_cmd(message: Message):
    await message.answer("أهلاً بك! أنا أستاذك الفرنسي. 🇫🇷\nأرسل لي أي جملة بالفرنسية وسأصححها لك فوراً.")

@dp.message(F.text)
async def handle_text(message: Message):
    await message.answer("جاري التحقق... ⏳")
    try:
        correction = await get_correction(message.text)
        await message.answer(correction)
    except Exception as e:
        await message.answer(f"حدث خطأ: {str(e)}")

async def handle(request):
    return web.Response(text="Bot is running!")

async def start_web_server():
    app = web.Application()
    app.router.add_get('/', handle)
    runner = web.AppRunner(app)
    await runner.setup()
                port = int(os.environ.get("PORT", 8080))
            site = web.TCPSite(runner, '0.0.0.0', port)
    await site.start()

async def main():
    asyncio.create_task(start_web_server())
    print("Bot is starting...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
