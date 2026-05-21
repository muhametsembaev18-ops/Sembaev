import telebot
from telebot import types
import sqlite3
from datetime import datetime
import random


TOKEN = "YOUR_TELEGRAM_BOT_TOKEN_HERE"
bot = telebot.TeleBot(TOKEN)

#sqlite3 для хранения истории сообщений (по ТЗ)

def init_db():
    conn = sqlite3.connect("tg_chef_history.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            username TEXT,
            message TEXT,
            timestamp TEXT
        )
    """)
    conn.commit()
    conn.close()

def save_to_db(user_id, username, message):
    try:
        conn = sqlite3.connect("tg_chef_history.db")
        cursor = conn.cursor()
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cursor.execute("INSERT INTO history (user_id, username, message, timestamp) VALUES (?, ?, ?, ?)", 
                       (user_id, username, message, timestamp))
        conn.commit()
        conn.close()
    except sqlite3.Error as e:
        print(f"Ошибка БД: {e}")

#рецепты и советы шефа (по ТЗ)
CHEF_TIPS = [
    "Чтобы лук не резал глаза, смочите нож ледяной водой перед нарезкой. 🧅",
    "Всегда прогревайте сковороду перед тем, как выложить на нее мясо или овощи. 🔥",
    "Если пересолили суп, бросьте в него целую очищенную картофелину — она впитает лишнюю соль. 🥔",
    "Добавляйте щепотку соли даже в сладкую выпечку, чтобы раскрыть вкус шоколада и сахара. 🍫"
]

RECIPES = {
    "борщ": "🍲 Рецепт Борща:\n1. Сварите говяжий бульон (1.5-2 часа).\n2. Обжарьте свеклу, морковь и лук с томатной пастой.\n3. В бульон добавьте картофель и капусту, варите 15 мин.\n4. Добавьте зажарку, специи и варите еще 10 мин. Подавайте со сметаной!",
    "куриный суп": "🍜 Куриный суп:\n1. Отварите куриное филе с луковицей.\n2. Достаньте лук, добавьте нарезанный картофель и морковь.\n3. За 5 минут до готовности засыпьте вермишель, зелень и соль по вкусу.",
    "стейк": "🥩 Идеальный стейк:\n1. Достаньте мясо из холодильника за 30 минут до готовности.\n2. Натрите солью, перцем и растительным маслом.\n3. Жарьте на раскаленной сковороде по 2.5 минуты с каждой стороны. Дайте 'отдохнуть' 5 минут.",
    "плов": "🥘 Плов классический:\n1. Обжарьте в казане лук, мясо и много моркови.\n2. Залейте кипятком, добавьте специи (зиру). Тушите 20 мин.\n3. Засыпьте промытый рис, добавьте головку чеснока, залейте водой на 1.5 см выше риса и варите под крышкой.",
    "карбонара": "🍝 Паста Карбонара:\n1. Отварите спагетти до состояния аль-денте.\n2. Обжарьте бекон. Смешайте 2 желтка и тертый пармезан в миске.\n3. Переложите горячую пасту к бекону, снимите с огня, влейте яично-сырную смесь и быстро перемешайте.",
    "цезарь": "🥗 Салат Цезарь:\n1. Обжарьте кусочки куриного филе.\n2. Нарвите листья салата Романо, добавьте сухарики и курицу.\n3. Заправьте соусом Цезарь и посыпьте пармезаном.",
    "блины": "🥞 Тонкие блины:\n1. Взбейте 3 яйца с 2 ст.л. сахара и щепоткой соли.\n2. Добавьте 500 мл молока и 200 г муки, перемешайте без комочков.\n3. Добавьте 3 ст.л. растительного масла. Выпекайте на раскаленной сковороде.",
    "сырники": "🧀 Пышные сырники:\n1. Смешайте 400 г творога, 1 яйцо, 2 ст.л. сахара и 3 ст.л. муки.\n2. Сформируйте шарики, обваляйте в муке.\n3. Обжаривайте на среднем огне по 4-5 минут с каждой стороны под крышкой.",
    "шарлотка": "🥮 Шарлотка с яблоками:\n1. Взбейте 4 яйца с 1 стаканом сахара до белой пены.\n2. Аккуратно подмешайте 1 стакан муки.\n3. Нарежьте 3 яблока в форму, залейте тестом. Выпекайте при 180°C около 35-40 минут.",
    "яичница": "🍳 Идеальная яичница:\n1. Разогрейте каплю сливочного масла на сковороде.\n2. Разбейте 2 яйца так, чтобы не повредить желток.\n3. Готовьте на медленном огне 3-4 минуты. Посолите только белок."
}

#логика бота 
# Ответ на команду /start 
@bot.message_handler(commands=['start'])
def send_welcome(message):
    save_to_db(message.from_user.id, message.from_user.username, message.text)
    bot.reply_to(message, f"привет, {message.from_user.first_name}! Я твой персональный Шеф-Повар бот. Готов подсказать лучшие рецепты. Используй меню или просто напиши название блюда!")
    
    # Создаем удобные кнопки в интерфейсе Telegram
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    btn_menu = types.KeyboardButton("📖 Меню блюд")
    btn_tip = types.KeyboardButton("💡 Совет шефа")
    btn_breakfast = types.KeyboardButton("🍳 Быстрый завтрак")
    btn_help = types.KeyboardButton("❓ Помощь")
    btn_art = types.KeyboardButton("фото повара")
    markup.add(btn_menu, btn_tip, btn_breakfast, btn_help, btn_art)
    
    bot.send_message(
        message.chat.id, 
        f"Привет, {message.from_user.first_name}! 👋 Я твой персональный Шеф-Повар бот. "
        f"Готов подсказать лучшие рецепты. Используй меню или просто напиши название блюда!", 
        reply_markup=markup
    )

# Обработка текстовых сообщений
@bot.message_handler(content_types=['text'])
def handle_text(message):
    # Защита от пустого ввода или пробелов (по ТЗ)
    user_text = message.text.strip()
    if not user_text:
        bot.reply_to(message, "Ваше сообщение пустое! Напишите что-нибудь. 🧐")
        return
        
    save_to_db(message.from_user.id, message.from_user.username, user_text)
    text_lower = user_text.lower()

    # Проверка базовых команд и кнопок
    if text_lower in ["привет", "йоу", "hi", "hello"]:
        bot.reply_to(message, "И снова привет! На нашей кухне всегда рады гостям. Что приготовим? 👨‍🍳")
        return
    
    if text_lower in ["помощь", "❓ помощь", "команды"]:
        bot.reply_to(message, "📍 Мои кулинарные команды:\n"
                             "• Напиши название блюда (борщ, плов, блины, шарлотка, цезарь, карбонара, сырники)\n"
                             "• Нажми '📖 Меню блюд', чтобы увидеть весь список\n"
                             "• Нажми '💡 Совет шефа' для кулинарного лайфхака\n"
                             "• Напиши 'яйца', чтобы узнать время их варки")
        return

    if text_lower in ["меню", "📖 меню блюд"]:
        available_dishes = ", ".join([dish.capitalize() for dish in RECIPES.keys()])
        bot.reply_to(message, f"📋 В моем меню есть рецепты для: {available_dishes}. Просто напиши название!")
        return

    if text_lower in ["совет", "💡 совет шефа", "лайфхак"]:
        bot.reply_to(message, f"💡 Кулинарный лайфхак:\n{random.choice(CHEF_TIPS)}")
        return

    if text_lower in ["завтрак", "🍳 быстрый завтрак"]:
        bot.reply_to(message, f"Отличный выбор на утро!\n\n{RECIPES['яичница']}")
        return

    if text_lower in ["сколько варить яйца", "яйца", "варка яиц"]:
        bot.reply_to(message, " Время варки яиц после закипания:\n• Всмятку: 3-4 минуты\n• В мешочек: 5-6 минут\n• Вкрутую: 8-10 минут.")
        return
        
    if text_lower in ["как дела?", "как дела"]:
        bot.reply_to(message, "На кухне всё горит и шкворчит! Готовлю новые кулинарные шедевры. 😉")
        return

    if text_lower in ["автор", "создатель"]:
        bot.reply_to(message, "Меня создал Muhaaaaa!")
        return

    if text_lower in ["пока", "до свидания"]:
        bot.reply_to(message, "Приятного аппетита! Заходи, если проголодаешься! 🥣")
        return

    # Поиск рецепта по ключевому слову в словаре (покрывает еще 10+ вариантов ввода)
    for dish in RECIPES:
        if dish in text_lower:
            bot.reply_to(message, RECIPES[dish])
            return

    # Обработка неизвестной команды 
    bot.reply_to(message, "Я пока не знаю рецепта этого блюда. 😔 Напиши 'помощь', чтобы посмотреть список доступных команд!")

# Запуск бота
if __name__ == "__main__":
    init_db()
    print("браток твой бот работает! ")
    bot.infinity_polling()
