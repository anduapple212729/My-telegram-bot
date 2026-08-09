import os
import asyncio
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

TOKEN = os.environ.get("BOT_TOKEN")

# ሊጠፉ የሚገቡ መጥፎ ቃላት ዝርዝር (እዚህ ላይ መጨመር ይችላሉ)
BANNED_WORDS = ["ስድብ1", "መጥፎቃል2", "ስድብ3"]

# Render ሰርቨሩ ቦቱ በህይወት መኖሩን የሚያረጋግጥበት አነስተኛ ድረ-ገጽ
class HealthCheckHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-type", "text/plain")
        self.end_headers()
        self.wfile.write(b"Bot is running!")

def run_health_server():
    # ይህንን መስመር በዚህ መልኩ ያስተካክሉት (ነባሪውን 0 ያድርጉት)
    port = int(os.environ.get("PORT", 0))
    server = HTTPServer(('0.0.0.0', port), HealthCheckHandler)
    server.serve_forever()


# 1. የ /start ትዕዛዝ ሲላክ
async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("ሰላም! እኔ ግሩፕዎን የምጠብቅ ቦት ነኝ። በግሩፕዎ ውስጥ Admin አድርገው ይሾሙኝ።")

# 2. አዲስ ሰው ግሩፕ ውስጥ ሲገባ (Welcome Message)
async def welcome_new_member(update: Update, context: ContextTypes.DEFAULT_TYPE):
    for member in update.message.new_chat_members:
        # የቦቱ ስም ከሆነ Welcome አይልም
        if member.is_bot:
            continue
        user_name = member.first_name
        group_name = update.effective_chat.title
        await update.message.reply_text(f"እንኳን ወደ {group_name} በደህና መጡ {user_name}! 🙏")

# 3. መልዕክቶችን መቆጣጠር (መጥፎ ቃላትን ማጥፋት)
async def filter_messages(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.text:
        return
        
    # የተጠቃሚውን ፅሁፍ ወደ ትናንሽ ፊደላት ይቀይረዋል
    text = update.message.text.lower()
    
    # ሊጠፉ የሚገቡ ቃላት (እዚህ ጋር የፈለጉትን ያህል ይጨምሩ)
    banned_list = ["ስድብ1", "መጥፎቃል2", "ስድብ3"]
    
    for word in banned_list:
        if word in text:
            try:
                await update.message.delete()
                warning = await update.message.reply_text(f"⚠️ @{update.effective_user.username} አላስፈላጊ ቃላት መጠቀም የተከለከለ ነው!")
                await asyncio.sleep(5)
                await warning.delete()
            except Exception as e:
                print(f"Error deleting: {e}")
            break

def main():
    threading.Thread(target=run_health_server, daemon=True).start()
    app = Application.builder().token(TOKEN).build()

    # የ /start ትዕዛዝ
    app.add_handler(CommandHandler("start", start_command))
    
    # አዲስ ሰው ሲገባ የሚያውቀው መቆጣጠሪያ
    app.add_handler(MessageHandler(filters.StatusUpdate.NEW_CHAT_MEMBERS, welcome_new_member))
    
    # ሁሉንም የፅሁፍ መልዕክቶች የሚከታተለው መቆጣጠሪያ
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, filter_messages))

    print("ቦቱ ስራ ጀምሯል!")
    app.run_polling()

if __name__ == "__main__":
    main()
