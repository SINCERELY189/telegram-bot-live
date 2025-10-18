import time # Добавьте эту строку

import os # Добавьте эту строку для работы с переменными окружения
import telebot
# ...

# Теперь мы берем токен из переменной окружения, а не из кода
TOKEN = os.environ.get('BOT_TOKEN') 

# ... остальной код

# Создаем объект бота
bot = telebot.TeleBot(TOKEN)

# Словарь для хранения состояний и данных пользователей
user_data = {}

# Функция для создания и возврата главного меню
def main_menu():
    # Создаем объект клавиатуры
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    
    # Создаем кнопки
    btn1 = types.KeyboardButton("⭐ Узнать статус")
    btn2 = types.KeyboardButton("❓ Задать вопрос")
    btn3 = types.KeyboardButton("📞 Контакты")
    
    # Добавляем кнопки в разметку. Можно в одну строку, можно в несколько
    markup.row(btn1, btn2)
    markup.row(btn3)
    
    return markup


def get_exchange_rate():
    # URL публичного API для курса валют (пример)
    # Здесь используется тестовый API. В реальных проектах выбирают надежные сервисы (НБУ, ПриватБанк и т.д.)
    API_URL = "https://api.exchangerate-api.com/v4/latest/USD"
    
    try:
        response = requests.get(API_URL)
        data = response.json()
        
        # Получаем курсы доллара к евро и британскому фунту для примера
        usd_to_eur = data['rates']['EUR']
        usd_to_gbp = data['rates']['GBP']
        
        # Формируем читаемое сообщение
        result_message = (
            "💰 **Актуальный курс валют (на основе USD):**\n\n"
            f"1 USD = **{usd_to_eur:.2f} EUR**\n"
            f"1 USD = **{usd_to_gbp:.2f} GBP**\n\n"
            "Данные получены с внешнего API."
        )
        return result_message
        
    except Exception as e:
        return f"Произошла ошибка при получении данных: {e}"

# --- 2. Обработка команды /start ---
@bot.message_handler(commands=['start'])
def send_welcome(message):
    # Используем нашу новую функцию main_menu()
    bot.send_message(
        message.chat.id, 
        "Добро пожаловать в главное меню! Выберите, что вас интересует:",
        reply_markup=main_menu() # Здесь мы прикрепляем клавиатуру
    )

# Обработчик команды /exchange
@bot.message_handler(commands=['exchange'])
def handle_exchange(message):
    rate_info = get_exchange_rate()
    
    # Отправляем информацию о курсе. parse_mode='Markdown' позволяет форматировать текст.
    bot.send_message(
        message.chat.id, 
        rate_info,
        parse_mode='Markdown',
        reply_markup=main_menu()
    )

# Обработчик кнопки "⭐ Узнать статус"
@bot.message_handler(func=lambda message: message.text == "⭐ Узнать статус")
def handle_status(message):
    bot.send_message(message.chat.id, "Ваш текущий статус: **Активен**. Все в порядке.", reply_markup=main_menu())

# Обработчик кнопки "📞 Контакты"
@bot.message_handler(func=lambda message: message.text == "📞 Контакты")
def handle_contacts(message):
    bot.send_message(message.chat.id, "Служба поддержки: @SupportUser\nТелефон: +380 XX XXX XX XX", reply_markup=main_menu())

# Оставьте старый обработчик ЭХО-БОТА (или измените его):

# Обработчик кнопки "❓ Задать вопрос"
@bot.message_handler(func=lambda message: message.text == "❓ Задать вопрос")
def start_ask_name(message):
    chat_id = message.chat.id
    
    # 1. Меняем состояние пользователя на 'waiting_for_name'
    user_data[chat_id] = {'state': 'waiting_for_name'} 
    
    # 2. Отправляем вопрос
    bot.send_message(
        chat_id, 
        "Хорошо, давайте начнем. Как вас зовут?",
        reply_markup=telebot.types.ReplyKeyboardRemove() # Убираем меню, чтобы пользователь мог писать
    )


# Универсальный обработчик для всех текстовых сообщений
@bot.message_handler(content_types=['text'])
def handle_text_messages(message):
    chat_id = message.chat.id
    
    # Проверяем, есть ли пользователь в нашем словаре состояний
    if chat_id in user_data:
        current_state = user_data[chat_id]['state']
        
        # Если бот ждал имя:
        if current_state == 'waiting_for_name':
            # 1. Сохраняем имя
            user_data[chat_id]['name'] = message.text 
            
            # 2. Меняем состояние, чтобы перейти к следующему вапросу
            user_data[chat_id]['state'] = 'waiting_for_age'
            
            # 3. Задаем следующий вопрос
            bot.send_message(chat_id, f"Приятно познакомиться, {message.text}! Сколько вам лет?")
            
        # Если бот ждал возраст:
        elif current_state == 'waiting_for_age':
            # 1. Сохраняем возраст
            user_data[chat_id]['age'] = message.text 
            
            # 2. Сбрасываем состояние
            user_data[chat_id]['state'] = 'main_menu' 
            
            # 3. Отправляем итоговое сообщение и возвращаем меню
            name = user_data[chat_id]['name']
            age = user_data[chat_id]['age']
            
            bot.send_message(
                chat_id, 
                f"Спасибо, {name}! Я запомнил(а): вам {age} лет. Теперь вы можете пользоваться основным меню.",
                reply_markup=main_menu() # Возвращаем основное меню
            )
            
    # Если пользователь не находится ни в каком процессе, просто отправляем сообщение об ошибке (или обрабатываем другие кнопки меню)
    else:
        # Здесь мы можем обрабатывать другие кнопки меню ("⭐ Узнать статус" и т.д.)
        if message.text == "⭐ Узнать статус":
            handle_status(message) # Вызываем вашу существующую функцию
        elif message.text == "📞 Контакты":
            handle_contacts(message) # Вызываем вашу существующую функцию
        else:
             bot.send_message(chat_id, "Я не понял(а) эту команду. Пожалуйста, используйте кнопки меню.", reply_markup=main_menu())

# --- 4. Запуск бота (устойчивый к ошибкам для деплоя) ---

# Удаляем бесконечный опрос старого типа и добавляем новый
while True:
    try:
        print("Бот запущен. Ожидание сообщений...")
        # none_stop=True позволяет боту не останавливаться при ошибках
        # interval=3 — частота проверки новых сообщений
        bot.polling(none_stop=True, interval=3) 
    except Exception as e:
        print(f"Ошибка соединения или работы: {e}. Перезапуск через 15 секунд.")
        # Приостанавливаем выполнение, чтобы избежать блокировки от Telegram за слишком частые попытки
        time.sleep(15)