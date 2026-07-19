import logging
import json
import os
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

import database

# Enable logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Load config
CONFIG_FILE = 'telegram_config.json'

def load_config():
    if not os.path.exists(CONFIG_FILE):
        raise FileNotFoundError(f"Configuration file {CONFIG_FILE} not found.")
    with open(CONFIG_FILE, 'r') as f:
        return json.load(f)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send a message when the command /start is issued."""
    welcome_message = (
        "Welcome to your To-Do Bot!\n\n"
        "Here are the commands you can use:\n"
        "/add <task> - Add a new task\n"
        "/list - List all pending tasks\n"
        "/done <task_id> - Mark a task as completed\n"
    )
    await update.message.reply_text(welcome_message)

async def add_task(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Add a new task."""
    chat_id = update.effective_chat.id
    if not context.args:
        await update.message.reply_text("Please provide a task. Usage: /add <task>")
        return

    task_text = ' '.join(context.args)
    database.add_task(chat_id, task_text)
    await update.message.reply_text(f"Task added: {task_text}")

async def list_tasks(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """List all pending tasks."""
    chat_id = update.effective_chat.id
    tasks = database.get_tasks(chat_id)

    if not tasks:
        await update.message.reply_text("You have no pending tasks! Great job!")
        return

    message = "Your pending tasks:\n"
    for task in tasks:
        task_id = task[0]
        task_text = task[1]
        message += f"{task_id}. {task_text}\n"

    await update.message.reply_text(message)

async def complete_task(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Mark a task as completed."""
    chat_id = update.effective_chat.id
    if not context.args or not context.args[0].isdigit():
        await update.message.reply_text("Please provide a valid task ID. Usage: /done <task_id>")
        return

    task_id = int(context.args[0])
    success = database.complete_task(chat_id, task_id)

    if success:
        await update.message.reply_text(f"Task {task_id} marked as completed!")
    else:
        await update.message.reply_text(f"Task {task_id} not found or already completed.")

def main():
    """Start the bot."""
    # Initialize the database
    database.init_db()

    # Load configuration
    config = load_config()
    token = config.get('token')
    
    if not token:
        logger.error("No token provided in configuration file.")
        return

    # Create the Application and pass it your bot's token.
    application = ApplicationBuilder().token(token).build()

    # on different commands - answer in Telegram
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", start))
    application.add_handler(CommandHandler("add", add_task))
    application.add_handler(CommandHandler("list", list_tasks))
    application.add_handler(CommandHandler("done", complete_task))

    # Run the bot until the user presses Ctrl-C
    logger.info("Starting bot...")
    application.run_polling()

if __name__ == '__main__':
    main()
