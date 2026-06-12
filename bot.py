import os
import logging
import requests
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# Enable logging
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)

# Fetch environment variables
TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Sends a greeting message when /start is typed."""
    await update.message.reply_text(
        "👋 Hello! I am LanguageTool0_Bot.\n\n"
        "Send me any text, and I will check it for grammar, spelling, punctuation, and style!"
    )

async def check_grammar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Checks the user's text using the LanguageTool API."""
    user_text = update.message.text
    
    # LanguageTool Public Free API Endpoint
    api_url = "https://api.languagetool.org/v2/check"
    data = {
        'text': user_text,
        'language': 'en-US'
    }
    
    try:
        response = requests.post(api_url, data=data).json()
        matches = response.get("matches", [])
        
        if not matches:
            await update.message.reply_text("✨ Looks perfect! No grammar or spelling errors found.")
            return

        # Build the corrections report
        reply = "📝 **Here are some suggestions to improve your text:**\n\n"
        for i, match in enumerate(matches[:5], 1): # Limit to top 5 suggestions for readability
            message = match['message']
            rule_desc = match['rule']['description']
            
            # Extract replacements
            replacements = [rep['value'] for rep in match['replacements'][:3]]
            suggestions = ", ".join(f"'{r}'" for r in replacements) if replacements else "None"
            
            reply += f"⚠️ *Issue {i}:* {message}\n"
            reply += f"💡 *Suggestions:* {suggestions}\n\n"
            
        if len(matches) > 5:
            reply += f"Total issues found: {len(matches)}. Showing the first 5."

        await update.message.reply_text(reply, parse_mode="Markdown")

    except Exception as e:
        logger.error(f"Error calling LanguageTool API: {e}")
        await update.message.reply_text("❌ Sorry, I encountered an error while processing your text.")

def main():
    """Starts the bot."""
    if not TOKEN:
        logger.error("TELEGRAM_BOT_TOKEN environment variable missing!")
        return

    # Build the Application using python-telegram-bot v20+ async architecture
    application = Application.builder().token(TOKEN).build()

    # Handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, check_grammar))

    # Start the bot (Railway uses polling easily, or webhooks if required)
    logger.info("Bot is starting...")
    application.run_polling()

if __name__ == '__main__':
    main()
