from aiogram.types import KeyboardButton, ReplyKeyboardMarkup


def main_keyboard() -> ReplyKeyboardMarkup:
    """Main reply keyboard."""
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📊 Статус")],
            [
                KeyboardButton(text="👀 Кто онлайн?"),
                KeyboardButton(text="🔄 Sync"),
            ],
            [
                KeyboardButton(text="👤 Профиль"),
                KeyboardButton(text="🔗 Команда"),
            ],
        ],
        resize_keyboard=True,
        input_field_placeholder="Что делаем?",
    )


def onboarding_timezone_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📍 Определить автоматически")],
            [KeyboardButton(text=" Europe/Berlin (UTC+1)")],
            [KeyboardButton(text="🇺🇦 Europe/Kyiv (UTC+2)")],
            [KeyboardButton(text="🇷🇺 Europe/Moscow (UTC+3)")],
            [KeyboardButton(text="🌏 Другой...")],
        ],
        resize_keyboard=True,
        one_time_keyboard=True,
    )


def onboarding_active_time_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text="🌅 Утро"),
                KeyboardButton(text="☀️ День"),
            ],
            [
                KeyboardButton(text="🌆 Вечер"),
                KeyboardButton(text="🌙 Ночь"),
            ],
        ],
        resize_keyboard=True,
        one_time_keyboard=True,
    )


def onboarding_active_days_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📅 Будни")],
            [KeyboardButton(text="🎊 Выходные")],
            [KeyboardButton(text="🔄 Всегда")],
        ],
        resize_keyboard=True,
        one_time_keyboard=True,
    )


def onboarding_focus_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text="🗡 Леонардо"),
                KeyboardButton(text="🔧 Донателло"),
            ],
            [
                KeyboardButton(text="🍕 Микеланджело"),
                KeyboardButton(text="💪 Рафаэль"),
            ],
            [KeyboardButton(text="🧙 Сплинтер")],
        ],
        resize_keyboard=True,
        one_time_keyboard=True,
    )


def onboarding_work_style_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="✍️ Чепятать")],
            [KeyboardButton(text="🎬 Видосить")],
            [KeyboardButton(text="🐸 Мемить")],
        ],
        resize_keyboard=True,
        one_time_keyboard=True,
    )
