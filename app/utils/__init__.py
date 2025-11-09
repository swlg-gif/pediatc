from datetime import datetime, date

def calculate_age(birth_date):
    """Расчет возраста"""
    if not birth_date:
        return 0
    today = date.today()
    age = today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
    return age

def format_phone(phone):
    """Форматирование телефона"""
    if not phone:
        return ""
    
    # Убираем все нецифровые символы
    digits = ''.join(filter(str.isdigit, phone))
    
    if len(digits) == 11 and digits.startswith('7'):
        return f"+7 ({digits[1:4]}) {digits[4:7]}-{digits[7:9]}-{digits[9:]}"
    elif len(digits) == 10:
        return f"+7 ({digits[0:3]}) {digits[3:6]}-{digits[6:8]}-{digits[8:]}"
    else:
        return phone

def get_week_dates(start_date=None):
    """Получение дат недели"""
    if not start_date:
        start_date = date.today()
    
    # Находим понедельник
    start_week = start_date - timedelta(days=start_date.weekday())
    
    week_dates = []
    for i in range(7):
        week_dates.append(start_week + timedelta(days=i))
    
    return week_dates

def send_telegram_notification(chat_id, message, bot_token):
    """Отправка уведомления в Telegram"""
    import requests
    
    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": message,
        "parse_mode": "HTML"
    }
    
    try:
        response = requests.post(url, json=payload)
        return response.status_code == 200
    except:
        return False