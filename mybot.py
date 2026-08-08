import os
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# ቶክኑን ከሰርቨሩ Environment Variable (ሚስጥራዊ ሳጥን) ውስጥ ያነባል
TOKEN = os.environ.get("BOT_TOKEN")

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_name = update.effective_user.first_name
    await update.message.reply_text(f"ሰላም {user_name}! እንኳን ወደ እኔ ቦት በደህና መጡ።")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_text = update.message.text
    await update.message.reply_text(f"የላኩልኝ መልዕክት፦ '{user_text}' ደርሶኛል።")

def main():
    print("ቦቱ እየተነሳ ነው...")
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("ቦቱ ስራ ጀምሯል!")
    app.run_polling()

if __name__ == "__main__":
    main()
