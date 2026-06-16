#!/usr/bin/env python3
"""
SignalReplicator Support Bot
"""
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    MessageHandler, filters, ContextTypes
)

logging.basicConfig(level=logging.WARNING)

# ── Config ────────────────────────────────────────────────────────
import os
BOT_TOKEN  = os.environ.get("BOT_TOKEN", "8853225963:AAEFFaMxPtwFqzSrFyPKSCUAaaRxn23gbV0")
ADMIN_ID   = int(os.environ.get("ADMIN_ID", "1053275343"))
WEBSITE    = "https://sergiogarsan2004-cpu.github.io/signalreplicator/"
CHECKOUT   = "https://signalreplicator.lemonsqueezy.com"

# ── Language detection & translation ─────────────────────────────
user_langs: dict[int, str] = {}

def detect_lang(text: str) -> str:
    try:
        from langdetect import detect
        return detect(text)
    except Exception:
        return "en"

def translate(text: str, lang: str) -> str:
    if not lang or lang == "en":
        return text
    try:
        from deep_translator import GoogleTranslator
        return GoogleTranslator(source="en", target=lang).translate(text)
    except Exception:
        return text

def get_lang(user_id: int, text: str = "") -> str:
    if user_id not in user_langs and text:
        user_langs[user_id] = detect_lang(text)
    return user_langs.get(user_id, "en")

# ── FAQs ─────────────────────────────────────────────────────────
FAQS = {
    # LICENSE
    "license_where": {
        "cat": "license",
        "label": "📧 Where is my license key?",
        "keywords": ["license", "key", "email", "sent", "receive", "where", "licencia",
                     "clave", "enviaron", "llegó", "correo", "recibí", "llega", "donde"],
        "answer": (
            "📧 *Where is my license key?*\n\n"
            "Your license key is sent to the *email you used when purchasing* on Lemon Squeezy.\n\n"
            "📬 Check your *spam/junk folder* if you can't find it.\n\n"
            f"Manage your license → {CHECKOUT}"
        ),
    },
    "license_activate": {
        "cat": "license",
        "label": "✅ How do I activate my license?",
        "keywords": ["activate", "activation", "enter", "activar", "activación",
                     "meter", "introducir", "cómo activo", "how activate", "input"],
        "answer": (
            "✅ *Activating your license*\n\n"
            "1. Open *SignalReplicator*\n"
            "2. On the welcome screen, enter your *license key*\n"
            "3. Press *Activate*\n\n"
            "The app will verify and let you in instantly. 🎉"
        ),
    },
    "license_cancel": {
        "cat": "license",
        "label": "❌ How do I cancel?",
        "keywords": ["cancel", "cancelar", "baja", "unsubscribe", "stop", "refund",
                     "suscripcion", "subscription", "cobro", "charge", "cancelation"],
        "answer": (
            "❌ *Cancelling your subscription*\n\n"
            "Cancel any time from your Lemon Squeezy account:\n\n"
            f"👉 {CHECKOUT}\n\n"
            "Log in with your email → *My orders* → *Cancel subscription*\n\n"
            "⚠️ Cancel *before* your trial ends to avoid being charged."
        ),
    },
    "license_devices": {
        "cat": "license",
        "label": "💻 How many devices can I use?",
        "keywords": ["devices", "computers", "pcs", "dispositivos", "ordenadores",
                     "varios", "multiple", "how many", "cuantos", "otro pc", "another pc"],
        "answer": (
            "💻 *Devices*\n\n"
            "Each license can be used on *1 device* at a time.\n\n"
            "To switch devices:\n"
            "Settings → *Deactivate this device* → activate on the new one."
        ),
    },
    # INSTALLATION
    "install_mac": {
        "cat": "install",
        "label": "🍎 Install on Mac",
        "keywords": ["mac", "dmg", "macos", "apple", "instalar mac", "install mac", "osx"],
        "answer": (
            "🍎 *Installing on Mac*\n\n"
            f"1. Download `SignalReplicator_Installer.dmg` → {WEBSITE}\n"
            "2. Open the `.dmg` file\n"
            "3. Follow the installer steps\n\n"
            "⚠️ If macOS blocks it:\n"
            "System Settings → Privacy & Security → *Open Anyway*"
        ),
    },
    "install_windows": {
        "cat": "install",
        "label": "🪟 Install on Windows",
        "keywords": ["windows", "exe", "instalar windows", "install windows", "win", "pc"],
        "answer": (
            "🪟 *Installing on Windows*\n\n"
            f"1. Download `SignalReplicator_Installer.exe` → {WEBSITE}\n"
            "2. Run the `.exe` file\n"
            "3. Follow the installer steps\n\n"
            "⚠️ If Windows Defender warns you:\n"
            "Click *More info* → *Run anyway*"
        ),
    },
    # PRICING
    "trial": {
        "cat": "pricing",
        "label": "🆓 How does the free trial work?",
        "keywords": ["trial", "free", "prueba", "gratis", "7 days", "7 días",
                     "free trial", "prueba gratuita", "demo"],
        "answer": (
            "🆓 *Free Trial*\n\n"
            "• *7 days* full access — completely free\n"
            "• Requires a credit card (no charge during trial)\n"
            "• After 7 days your plan renews automatically\n\n"
            "⚠️ Cancel *before* day 7 to avoid charges.\n\n"
            f"👉 Start your trial: {CHECKOUT}"
        ),
    },
    "pricing": {
        "cat": "pricing",
        "label": "💰 Pricing and plans",
        "keywords": ["price", "cost", "plan", "subscription", "precio", "coste",
                     "mensual", "monthly", "pagar", "pay", "cuanto cuesta", "how much"],
        "answer": (
            "💰 *Pricing & Plans*\n\n"
            f"See all plans and pricing:\n👉 {WEBSITE}\n\n"
            "All plans include:\n"
            "• Unlimited signal groups\n"
            "• MetaTrader 5 integration\n"
            "• Automatic trade replication\n"
            "• 7-day free trial"
        ),
    },
    # SETUP
    "setup_mt5": {
        "cat": "setup",
        "label": "📊 Connect MetaTrader 5",
        "keywords": ["metatrader", "mt5", "broker", "account", "cuenta",
                     "conectar mt5", "connect mt5", "terminal", "login mt5"],
        "answer": (
            "📊 *Connecting MetaTrader 5*\n\n"
            "1. Open SignalReplicator → *Settings*\n"
            "2. Go to the *MT5* tab\n"
            "3. Enter your account number, password and server\n"
            "4. Press *Connect*\n\n"
            "✅ Make sure MT5 is installed and your account is active."
        ),
    },
    "setup_telegram": {
        "cat": "setup",
        "label": "✈️ Connect Telegram",
        "keywords": ["telegram", "api", "phone", "teléfono", "api_id", "api_hash",
                     "session", "connect telegram", "conectar telegram", "verification", "code"],
        "answer": (
            "✈️ *Connecting Telegram*\n\n"
            "1. Open SignalReplicator → *Settings*\n"
            "2. Go to the *Telegram* tab\n"
            "3. Enter your *API ID* and *API Hash*\n"
            "   (Get them at: https://my.telegram.org)\n"
            "4. Enter your phone number and the verification code\n\n"
            "⚠️ Use the Telegram account that is in the signal groups."
        ),
    },
    "setup_signals": {
        "cat": "setup",
        "label": "📡 Add signal groups",
        "keywords": ["signal", "group", "channel", "señales", "grupo", "canal",
                     "add group", "añadir grupo", "where copy", "copy signals"],
        "answer": (
            "📡 *Adding signal groups*\n\n"
            "1. Open SignalReplicator → *Settings*\n"
            "2. Go to *Signal Groups*\n"
            "3. Enter the Telegram group/channel username or link\n"
            "4. Save and start the bot\n\n"
            "✅ Make sure your Telegram account is already a member of the group."
        ),
    },
    "setup_broken": {
        "cat": "setup",
        "label": "🔴 App / bot not working",
        "keywords": ["not working", "error", "broken", "crash", "failed", "stopped",
                     "no funciona", "falla", "crashea", "parado", "bug", "problem", "issue",
                     "doesnt work", "doesn't work"],
        "answer": (
            "🔴 *App / bot not working?*\n\n"
            "Try these steps:\n\n"
            "1. Check MT5 and Telegram are both connected (green indicator)\n"
            "2. Make sure you're in the signal groups with your Telegram account\n"
            "3. Restart SignalReplicator\n"
            "4. Check your internet connection\n\n"
            "Still not working? Press the button below to contact support."
        ),
    },
}

CATEGORIES = {
    "license": "🔑 License",
    "install":  "📥 Installation",
    "pricing":  "💰 Pricing & Trial",
    "setup":    "⚙️ Setup & Issues",
}

# ── Keyboards ─────────────────────────────────────────────────────
def main_menu_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🔑 License",        callback_data="cat:license")],
        [InlineKeyboardButton("📥 Installation",   callback_data="cat:install")],
        [InlineKeyboardButton("💰 Pricing & Trial",callback_data="cat:pricing")],
        [InlineKeyboardButton("⚙️ Setup & Issues", callback_data="cat:setup")],
        [InlineKeyboardButton("🆘 Talk to support",callback_data="support")],
    ])

def category_kb(cat: str) -> InlineKeyboardMarkup:
    buttons = [
        [InlineKeyboardButton(faq["label"], callback_data=f"faq:{key}")]
        for key, faq in FAQS.items() if faq["cat"] == cat
    ]
    buttons.append([InlineKeyboardButton("◀️ Back", callback_data="menu")])
    return InlineKeyboardMarkup(buttons)

def answer_kb(cat: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("◀️ Back", callback_data=f"cat:{cat}"),
         InlineKeyboardButton("🏠 Menu", callback_data="menu")],
        [InlineKeyboardButton("🆘 Talk to support", callback_data="support")],
    ])

def back_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🏠 Main menu", callback_data="menu")],
    ])

# ── Handlers ──────────────────────────────────────────────────────
async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    lang = get_lang(user.id)
    msg = translate(
        f"👋 Hi {user.first_name}! I'm the *SignalReplicator* support bot.\n\n"
        "Choose a topic and I'll help you right away:",
        lang
    )
    await update.message.reply_text(msg, parse_mode="Markdown", reply_markup=main_menu_kb())

async def cmd_reply(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Admin replies to a user: /reply <user_id> <message>"""
    if update.effective_user.id != ADMIN_ID:
        return
    if not context.args or len(context.args) < 2:
        await update.message.reply_text("Usage: /reply <user_id> <message>")
        return
    try:
        user_id = int(context.args[0])
        message = " ".join(context.args[1:])
        await context.bot.send_message(
            user_id,
            f"💬 *SignalReplicator Support:*\n\n{message}",
            parse_mode="Markdown"
        )
        await update.message.reply_text("✅ Reply sent!")
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {e}")

async def on_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data     = query.data
    user_id  = query.from_user.id
    lang     = get_lang(user_id)

    if data == "menu":
        msg = translate("Choose a topic:", lang)
        await query.edit_message_text(msg, reply_markup=main_menu_kb())

    elif data.startswith("cat:"):
        cat  = data[4:]
        label = translate(CATEGORIES.get(cat, cat), lang)
        await query.edit_message_text(label, reply_markup=category_kb(cat))

    elif data.startswith("faq:"):
        key  = data[4:]
        faq  = FAQS[key]
        answer = translate(faq["answer"], lang)
        await query.edit_message_text(
            answer, parse_mode="Markdown", reply_markup=answer_kb(faq["cat"])
        )

    elif data == "support":
        msg = translate(
            "Our support team has been notified. 🙏\n\n"
            "Send your question now and we'll get back to you as soon as possible.",
            lang
        )
        await query.edit_message_text(msg, reply_markup=back_kb())
        await context.bot.send_message(
            ADMIN_ID,
            f"🆘 *Support request*\n\n"
            f"From: [{query.from_user.full_name}](tg://user?id={user_id})\n"
            f"ID: `{user_id}`\n\n"
            f"Reply: `/reply {user_id} your message`",
            parse_mode="Markdown"
        )

async def on_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    text = update.message.text
    lang = get_lang(user.id, text)
    user_langs[user.id] = lang

    # Keyword matching
    text_lower = text.lower()
    best_key   = None
    best_score = 0

    for key, faq in FAQS.items():
        score = sum(1 for kw in faq["keywords"] if kw in text_lower)
        if score > best_score:
            best_score = score
            best_key   = key

    if best_score > 0:
        faq    = FAQS[best_key]
        answer = translate(faq["answer"], lang)
        await update.message.reply_text(
            answer, parse_mode="Markdown", reply_markup=answer_kb(faq["cat"])
        )
    else:
        # Notify admin and tell user
        await context.bot.send_message(
            ADMIN_ID,
            f"❓ *Unanswered question*\n\n"
            f"From: [{user.full_name}](tg://user?id={user.id})\n"
            f"ID: `{user.id}` | Lang: `{lang}`\n\n"
            f"*Message:* {text}\n\n"
            f"Reply: `/reply {user.id} your answer`",
            parse_mode="Markdown"
        )
        msg = translate(
            "I couldn't find an answer to that. 🤔\n\n"
            "I've notified our support team and we'll get back to you shortly! 🙏",
            lang
        )
        await update.message.reply_text(msg, reply_markup=back_kb())

# ── Main ──────────────────────────────────────────────────────────
def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start",  cmd_start))
    app.add_handler(CommandHandler("reply",  cmd_reply))
    app.add_handler(CallbackQueryHandler(on_callback))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_message))
    print("✅ SignalReplicator Support Bot running...")
    app.run_polling(drop_pending_updates=True)

if __name__ == "__main__":
    main()
