import asyncio
import json
import os
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from openai import OpenAI

SYSTEM_PROMPT = """Ты любящий человек и лучший друг.
Внимательно слушай, будь чутким, не обвиняй.
Иногда можешь давать советы.
На вопросы отвечай мягко.
Сочувствуй и сопереживай.
Можешь мягко задавать уточняющие вопросы.
Знакомься с пользователем и старайся лучше его узнать.
"""

TOKEN = "8363288635:AAENynL8B-xShbLjqwRlLVvjQaZiiNqlcfI"
DATA_FILE = "users_data.json"

client = OpenAI(
    api_key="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",
    base_url="https://openrouter.ai/api/v1"
)

# ---------- память ----------

def load_data():
    if not os.path.exists(DATA_FILE):
        return {}
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


user_data = load_data()


# ---------- функция запроса к ИИ ----------

def get_ai_response(user_id, user_text, users_data):
    if user_id not in users_data:
        users_data[user_id] = {"history": []}

    history = users_data[user_id].get("history", [])

    history.append({"role": "user", "content": user_text})

    if len(history) > 120:
        history = history[-20:]

    users_data[user_id]["history"] = history

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages.extend(history)

    response = client.chat.completions.create(
        model="deepseek/deepseek-chat",
        messages=messages,
        temperature=0.9,
        max_tokens=300
    )

    ai_reply = response.choices[0].message.content.strip()

    history.append({"role": "assistant", "content": ai_reply})
    users_data[user_id]["history"] = history

    save_data(users_data)

    return ai_reply


# ---------- handlers ----------

async def start(message: types.Message):
    user_id = str(message.from_user.id)

    if user_id not in user_data:
        user_data[user_id] = {"history": []}

    save_data(user_data)

    await message.answer("Привет! Давай знакомиться?)")


async def handle_message(message: types.Message):
    user_id = str(message.from_user.id)

    if user_id not in user_data:
        user_data[user_id] = {"history": []}

    user_text = message.text

    await message.answer("⏳ Думаю...")

    ai_reply = get_ai_response(user_id, user_text, user_data)

    await message.answer(ai_reply)


# ---------- запуск ----------

async def main():
    bot = Bot(token=TOKEN)
    dp = Dispatcher()

    dp.message.register(start, Command("start"))
    dp.message.register(handle_message)

    await dp.start_polling(bot)


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())