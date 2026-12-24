
import json
import os
import logging

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
)

logging.basicConfig(level=logging.INFO)
DATA_FILE = "watchlists.json"


def load_data():
    try:
        with open(DATA_FILE, "r") as file:
            return json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def save_data(data):
    with open(DATA_FILE, "w") as file:
        json.dump(data, file, indent=2)


def main_menu():
    keyboard = [
        [InlineKeyboardButton("🔴 Username Monitoring", callback_data="monitor")],
        [InlineKeyboardButton("📋 Watchlist Management", callback_data="watchlist")],
        [
            InlineKeyboardButton("🔎 Check Username", callback_data="check"),
            InlineKeyboardButton("🔔 Notifications", callback_data="notifications"),
        ],
        [
            InlineKeyboardButton("📜 History", callback_data="history"),
            InlineKeyboardButton("⚙️ Settings", callback_data="settings"),
        ],
        [InlineKeyboardButton("❓ Help & Support", callback_data="help")],
    ]
    return InlineKeyboardMarkup(keyboard)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🔴 SCOUT\n\n"
        "Your Telegram username monitoring assistant.\n\n"
        "Choose an option below or use /help.",
        reply_markup=main_menu(),
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "SCOUT COMMANDS\n\n"
        "/check username - Check a username (checking feature is being built)\n"
        "/watch username - Add to your watchlist\n"
        "/unwatch username - Remove from your watchlist\n"
        "/list - View your watchlist\n"
        "/start - Open SCOUT\n"
        "/help - Show this help message"
    )


async def watch(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Usage: /watch username")
        return

    username = context.args[0].lstrip("@").lower()
    data = load_data()
    user_id = str(update.effective_user.id)

    data.setdefault(user_id, [])
    if username not in data[user_id]:
        data[user_id].append(username)
        save_data(data)
        await update.message.reply_text(f"Added @{username} to your watchlist.")
    else:
        await update.message.reply_text(f"@{username} is already on your watchlist.")


async def unwatch(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Usage: /unwatch username")
        return

    username = context.args[0].lstrip("@").lower()
    data = load_data()
    user_id = str(update.effective_user.id)

    if username in data.get(user_id, []):
        data[user_id].remove(username)
        save_data(data)
        await update.message.reply_text(f"Removed @{username}.")
    else:
        await update.message.reply_text(f"@{username} wasn't in your watchlist.")


async def list_watchlist(update: Update, context: ContextTypes.DEFAULT_TYPE):
    data = load_data()
    usernames = data.get(str(update.effective_user.id), [])

    if not usernames:
        await update.message.reply_text("Your watchlist is empty. Use /watch username.")
        return

    message = "YOUR SCOUT WATCHLIST\n\n"
    message += "\n".join(f"• @{name}" for name in usernames)
    await update.message.reply_text(message)


async def check(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Usage: /check username")
        return

    username = context.args[0].lstrip("@")
    await update.message.reply_text(
        f"SCOUT received @{username}.\n\n"
        "Live availability checking is not connected yet. "
        "SCOUT will not label a username available without a verified check."
    )


async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    messages = {
        "monitor": "🔴 USERNAME MONITORING\n\nMonitoring features are being built.",
        "watchlist": "📋 WATCHLIST MANAGEMENT\n\nUse /watch username, /unwatch username, and /list.",
        "check": "🔎 CHECK USERNAME\n\nUse /check username. Live checking is not connected yet.",
        "notifications": "🔔 NOTIFICATIONS\n\nNotification settings are coming soon.",
        "history": "📜 HISTORY\n\nYour check history feature is coming soon.",
        "settings": "⚙️ SETTINGS\n\nYour settings panel is coming soon.",
        "help": "❓ HELP & SUPPORT\n\nUse /help to see SCOUT's commands.",
    }

    await query.message.reply_text(messages.get(query.data, "Unknown option."))


def main():
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        raise RuntimeError("TELEGRAM_BOT_TOKEN is missing.")

    app = Application.builder().token(token).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("watch", watch))
    app.add_handler(CommandHandler("unwatch", unwatch))
    app.add_handler(CommandHandler("list", list_watchlist))
    app.add_handler(CommandHandler("check", check))
    app.add_handler(CallbackQueryHandler(button_handler))

    print("SCOUT is starting...")
    app.run_polling()


if __name__ == "__main__":
    main()
