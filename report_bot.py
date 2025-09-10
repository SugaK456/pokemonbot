from telegram import Update
from telegram.ext import Application, CommandHandler, CallbackContext

# --- CONFIG ---
BOT_TOKEN = "8269413499:AAGqoCc-kbGBu777uSramZyorQtKdW5LKcw"
ADMIN_CHANNEL = -1002927370950   # ID del tuo canale privato

# --- COMANDO /report ---
async def report(update: Update, context: CallbackContext):
    segnalante = update.effective_user.mention_html()

    segnalato = "❓ Nessun utente indicato"
    motivo = "❓ Nessun motivo indicato"

    # Caso 1: risposta a un messaggio
    if update.message.reply_to_message:
        segnalato = update.message.reply_to_message.from_user.mention_html()
        motivo = " ".join(context.args) if context.args else "❓ Nessun motivo indicato"

    # Caso 2: comando con @username
    elif context.args and context.args[0].startswith("@"):
        segnalato = context.args[0]
        motivo = " ".join(context.args[1:]) if len(context.args) > 1 else "❓ Nessun motivo indicato"

    # Caso 3: solo motivo, senza utente
    elif context.args:
        motivo = " ".join(context.args)

    messaggio = (
        f"🚨 <b>Nuova segnalazione!</b>\n\n"
        f"👤 Segnalante: {segnalante}\n"
        f"👥 Segnalato: {segnalato}\n"
        f"📝 Motivo: {motivo}"
    )

    # Invia la segnalazione nel canale admin
    await context.bot.send_message(ADMIN_CHANNEL, messaggio, parse_mode="HTML")

    # Conferma all'utente
    await update.message.reply_text("✅ Segnalazione inviata!", parse_mode="HTML")

# --- MAIN ---
def main():
    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("report", report))

    print("🤖 Bot avviato e in ascolto...")
    app.run_polling()

if __name__ == "__main__":
    main()
