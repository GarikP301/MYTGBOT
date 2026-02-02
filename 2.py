import logging

from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import Message
from aiohttp import web

from mistralai import Mistral


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

PORT = 5000  
api_key = "QyyhXYqE2A3A4nhdCJa4pZPP5anVNBTC"
model = "mistral-large-latest"
client = Mistral(api_key=api_key)

BOT_TOKEN = '8193456719:AAHoLY2gohJXM7Y2sr4Z5owM8kCxkMjK3FM'

# Бот
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


# ⁡⁢⁣⁡⁢⁣⁣ОБРАБОТЧИК КОМАНДЫ СТАРТ⁡⁡
@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer('Привет! Я бот с подключенной нейросетью, отправь свой запрос', parse_mode = 'HTML')


# ⁡⁢⁣⁣ОБРАБОТЧИК ЛЮБОГО ТЕКСТОВОГО СООБЩЕНИЯ⁡
@dp.message(lambda message: message.text)
async def filter_messages(message: Message):
    chat_response = client.chat.complete(
    model= model,
    messages = [
        {
            "role": "system",
            "content": "",
        },
        {
            "role": "user",
            "content": message.text,
        },
    ]
    )
    text = chat_response.choices[0].message.content
    await message.answer(text, parse_mode = "Markdown")


# API
routes = web.RouteTableDef()


@routes.get("/")
async def index(request):
    """Используется для health check"""
    return web.Response(text="OK")


@routes.post(f"/{BOT_TOKEN}")
async def handle_webhook_request(request):
    """Обрабатывает webhook из telegram"""

    # Достаем токен
    url = str(request.url)
    index = url.rfind("/")
    token = url[index + 1 :]

    # Проверяем токен
    if token == BOT_TOKEN:
        request_data = await request.json()
        update = types.Update(**request_data)
        await dp._process_update(bot=bot, update=update)

        return web.Response(text="OK")
    else:
        return web.Response(status=403)


if __name__ == "__main__":
    logger.info("Сервер заработал ...")

    app = web.Application()
    app.add_routes(routes)
    web.run_app(app, host="0.0.0.0", port=PORT)



# URL: 
# ID: 
# key: 

# docker login <registry_name>.cr.cloud.ru -u <key_id> -p <secret_key>
# docker build --no-cache --tag <registry_name>.cr.cloud.ru/telegram-bot-example --platform linux/amd64 .
# docker push <registry_name>.cr.cloud.ru/telegram-bot-example

# https://api.telegram.org/bot<token>/getWebhookInfo
# https://api.telegram.org/bot<token>/deleteWebhook
# https://api.telegram.org/bot<token>/setWebhook?url=<url>/<token>
