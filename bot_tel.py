import sqlite3
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
import os

TOKEN = os.environ.get("BOT_TOKEN")  # Use environment variable for deployment

# --- DB Helpers ---
def save_chat_id(chat_id):
    conn = sqlite3.connect("scholarships.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS subscribers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            chat_id TEXT UNIQUE
        )
    """)
    cursor.execute("INSERT OR IGNORE INTO subscribers (chat_id) VALUES (?)", (chat_id,))
    conn.commit()
    conn.close()

def get_all_chat_ids():
    conn = sqlite3.connect("scholarships.db")
    cursor = conn.cursor()
    cursor.execute("SELECT chat_id FROM subscribers")
    ids = [row[0] for row in cursor.fetchall()]
    conn.close()
    return ids

# --- Commands ---
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.message.chat.id
    save_chat_id(chat_id)
    await update.message.reply_text(f"✅ Subscribed! You’ll get new scholarship alerts.")

async def latest(update: Update, context: ContextTypes.DEFAULT_TYPE):
    conn = sqlite3.connect("scholarships.db")
    cursor = conn.cursor()
    cursor.execute("SELECT title, link, deadline FROM scholarships ORDER BY date_scraped DESC LIMIT 5")
    rows = cursor.fetchall()
    conn.close()
    if not rows:
        await update.message.reply_text("No scholarships found.")
        return

    message = "📌 Latest Scholarships:\n\n"
    for title, link, deadline in rows:
        message += f"🎓 {title}\n⏳ Deadline: {deadline}\n🔗 {link}\n\n"

    await update.message.reply_text(message)

# --- Run Bot ---
def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("latest", latest))
    print("🤖 Bot running...")
    app.run_polling()

if __name__ == "__main__":
    main()
