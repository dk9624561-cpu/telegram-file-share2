import threading
import time
import os
import logging
import gradio as gr
import sqlite3
import database
import config
from bot import main as start_bot

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)

# Start the bot in a background thread with auto-reconnect
def run_bot_thread():
    while True:
        try:
            logger.info("Launching Telegram Bot runner...")
            start_bot()
        except Exception as e:
            logger.error(f"Bot encountered an error: {e}. Reconnecting in 5 seconds...", exc_info=True)
            time.sleep(5)

bot_thread = threading.Thread(target=run_bot_thread, daemon=True)
bot_thread.start()

# Build the Gradio web interface
def get_status():
    db_path = config.DATABASE_PATH or "database.db"
    if not os.path.exists(db_path):
        return "⏳ Database not initialized yet. Wait a few seconds for the bot to start."
        
    try:
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        
        # Read counts
        mappings = conn.execute("SELECT COUNT(*) FROM channel_mappings").fetchone()[0]
        users = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        lectures = conn.execute("SELECT COUNT(*) FROM lectures").fetchone()[0]
        admins = conn.execute("SELECT COUNT(*) FROM admins").fetchone()[0]
        downloads = conn.execute("SELECT COUNT(*) FROM downloads").fetchone()[0]
        
        status_md = f"""
        # 🟢 Telegram Bot Status: RUNNING
        
        ### 📊 System Statistics:
        * 🔗 **Active Channel Mappings:** `{mappings}`
        * 👤 **Total Administrators:** `{admins + 1}` (1 Owner + {admins} Sub-admins)
        * 🟢 **Active Subscribers:** `{users}`
        * 📖 **Total Lectures in Database:** `{lectures}`
        * 📥 **Total Downloads Processed:** `{downloads}`
        
        *Bot is running smoothly on cloud!*
        """
        return status_md
    except Exception as e:
        return f"⚠️ Error reading database: {e}"

# UI definition
with gr.Blocks(title="Telegram File Sharing Bot Dashboard") as demo:
    gr.HTML("<h1 style='text-align: center; color: #4F46E5; margin-bottom: 20px;'>🤖 Telegram File Sharing Bot</h1>")
    
    with gr.Row():
        with gr.Column():
            status_markdown = gr.Markdown(value=get_status())
            refresh_btn = gr.Button("🔄 Refresh Stats", variant="primary")
            refresh_btn.click(get_status, outputs=status_markdown)
            
    gr.HTML("<hr><p style='text-align: center; color: #6B7280;'>Hosted on Render</p>")

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 7860))
    demo.launch(server_name="0.0.0.0", server_port=port, css="footer {visibility: hidden}")
