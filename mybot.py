import os
import asyncio
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

TOKEN = os.environ.get("BOT_TOKEN")

# 1. ሊጠፉ የሚገቡ መጥፎ እና ግሩፑን የሚያንቋሽሹ ቃላት ዝርዝር (እዚህ ጋር መጨመር ይችላሉ)
BANNED_WORDS = [
    "ስድብ1", "መጥፎቃል2", "ስድብ3", "አራም", "አጭበርባሪ", 
    "የማይረባ ግሩፕ", "የውሸት ነው", "ጭልፊት", "አጭበርባሪዎች", "ጥላ ቢስ"
]

class HealthCheckHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-type", "text/plain")
        self.end_headers()
        self.wfile.write(b"Bot is running!")

def run_health_server():
    port = int(os.environ.get("PORT", 0))
    server = HTTPServer(('0.0.0.0', port), HealthCheckHandler)
    server.serve_forever()

# 2. የ /start ትዕዛዝ
async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("ሰላም! እኔ ግሩፕዎን የምጠብቅ ቦት ነኝ።")

# 3. አዲስ ባህሪ፦ ስለ ግሩፑ መግቢያ እና ማብራሪያ የሚሰጥ የ /about ትዕዛዝ
async def about_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    about_text = (
        "👋 እንኳን ወደ ግሩፓችን በደህና መጡ!\n\n"
        "📖 **ስለ ግሩፑ ባጭሩ፦**\n"
        "ይህ ግሩፕ የተከበሩ አባላት በአንድነት የሚወያዩበት፣ ጠቃሚ መረጃዎችን "
        "የሚለዋወጡበት እና እርስ በእርስ የሚደጋገፉበት ንጹህ ማህበረሰብ ነው።\n\n"
        "🚫 **የግሩፑ ህጎች፦**\n"
        "• መከባበር ግዴታ ነው፤\n"
        "• ሰዎችን ማጥላላት ወይም ማናደድ የተከለከለ ነው፤\n"
        "• ግሩፑን የሚያንቋሽሹ መልዕክቶች ወዲያውኑ ይጠፋሉ።\n\n"
        "ስለተቀላቀሉን እናመሰግናለን!"
    )
    await update.message.reply_text(about_text, parse_mode="Markdown")

# 4. አዲስ ሰው ሲገባ ሰላምታ መላክ
async def welcome_new_member(update: Update, context: ContextTypes.DEFAULT_TYPE):
    for member in update.message.new_chat_members:
        if member.is_bot:
            continue
        user_name = member.first_name
        group_name = update.effective_chat.title
        await update.message.reply_text(f"እንኳን ወደ {group_name} በደህና መጡ {user_name}! 🙏")

# 5. መልዕክቶችን መቆጣጠር (መጥፎ እና የሚያንቋሽሹ ቃላትን ማጥፋት)
async def filter_messages(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.text:
        return
        
    text = update.message.text.lower()
    
    for word in BANNED_WORDS:
        if word in text:
            try:
                await update.message.delete()
                warning = await update.message.reply_text(
                    f"⚠️ @{update.effective_user.username} በግሩፑ ላይ አላስፈላጊ ወይም ግሩፑን የሚያንቋሽሽ ንግግር መጠቀም የተከለከለ ነው!"
                )
                await asyncio.sleep(5)
                await warning.delete()
            except Exception as e:
                print(f"Error deleting message: {e}")
            break

def main():
    threading.Thread(target=run_health_server, daemon=True).start()
    app = Application.builder().token(TOKEN).build()

    # ትዕዛዞች
    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(CommandHandler("about", about_command)) # አዲሱ ትዕዛዝ
    
    # መቆጣጠሪያዎች
    app.add_handler(MessageHandler(filters.StatusUpdate.NEW_CHAT_MEMBERS, welcome_new_member))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, filter_messages))

    print("ቦቱ ስራ ጀምሯል!")
    app.run_polling()

if __name__ == "__main__":
    main()
