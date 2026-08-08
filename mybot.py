import os
import asyncio
from http.server import BaseHTTPRequestHandler, HTTPServer
import threading
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

TOKEN = os.environ.get("BOT_TOKEN")

# Render ሰርቨሩ ቦቱ በህይወት መኖሩን የሚያረጋግጥበት አነስተኛ ድረ-ገጽ
class HealthCheckHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-type", "text/plain")
        self.end_headers()
        self.wfile.write(b"Bot is running!")

def run_health_server():
    port = int(os.environ.get("PORT", 10000))
    server = HTTPServer(('0.0.0.0', port), HealthCheckHandler)
    print(f"Health check server running on port {port}")
    server.serve_forever()

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_name = update.effective_user.first_name
    await update.message.reply_text(f"ሰላም {user_name}! እንኳን ወደ እኔ ቦት በደህና መጡ።")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_text = update.message.text
    await update.message.reply_text(f"የላኩልኝ መልዕክት፦ '{user_text}' ደርሶኛል።")

def main():
    # የድረ-ገጽ ሰርቨሩን ከበስተጀርባ ማስነሳት
    threading.Thread(target=run_health_server, daemon=True).start()

    print("ቦቱ እየተነሳ ነው...")
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("ቦቱ ስራ ጀምሯል!")
    app.run_polling()

if __name__ == "__main__":
    main()
