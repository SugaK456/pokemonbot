import json
import datetime
from telegram import Update, User
from telegram.ext import Application, CommandHandler, MessageHandler, ContextTypes, filters

# ====== CONFIG ======
TOKEN = "8085754157:AAGrkNhMUXrf07f8VNjb8JOcXlesNJoTnQE"
ADMIN_IDS = [7611462526, 7759152780]
DATA_FILE = "data.json"
DAILY_LIMIT = 50

# ====== STORAGE ======
def load_data():
    try:
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    except:
        return {}

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

data = load_data()

# ====== XP HANDLING ======
def add_xp(user: User, amount: int):
    user_id = str(user.id)
    today = datetime.date.today().isoformat()

    if user_id not in data:
        data[user_id] = {"name": user.full_name, "xp": 0, "daily": {}, "total": 0}

    # reset giornaliero se giorno diverso
    if data[user_id]["daily"].get("date") != today:
        data[user_id]["daily"] = {"date": today, "xp": 0}

    # limite giornaliero
    if data[user_id]["daily"]["xp"] >= DAILY_LIMIT:
        return False

    # aggiungo xp (ma non oltre limite giornaliero)
    to_add = min(amount, DAILY_LIMIT - data[user_id]["daily"]["xp"])
    data[user_id]["xp"] += to_add
    data[user_id]["total"] += to_add
    data[user_id]["daily"]["xp"] += to_add

    save_data(data)
    return True

# ====== HANDLERS ======
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    if text and len(text) >= 30:
        added = add_xp(update.effective_user, 1)
        if added:
            await update.message.reply_text("✨ Hai guadagnato 1 XP!")

async def xp(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.effective_user.id)
    if user_id not in data:
        await update.message.reply_text("Non hai ancora XP.")
    else:
        xp_points = data[user_id]["xp"]
        await update.message.reply_text(f"🎮 {update.effective_user.first_name}, i tuoi XP attuali sono: {xp_points}")

async def allxp(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS:
        await update.message.reply_text("❌ Solo gli admin possono usare questo comando!")
        return

    if not data:
        await update.message.reply_text("Nessun dato XP registrato.")
        return

    msg = "📊 XP di tutti gli utenti:\n"
    for uid, info in data.items():
        msg += f"- {info['name']}: {info['xp']} XP\n"
    await update.message.reply_text(msg)

async def addxp(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS:
        await update.message.reply_text("❌ Solo gli admin possono usare questo comando!")
        return

    if len(context.args) < 2:
        await update.message.reply_text("Uso: /addxp @utente quantità")
        return

    try:
        amount = int(context.args[-1])
        user = update.message.reply_to_message.from_user if update.message.reply_to_message else update.effective_user
        added = add_xp(user, amount)
        if added:
            await update.message.reply_text(f"✅ Aggiunti {amount} XP a {user.first_name}")
        else:
            await update.message.reply_text("⚠️ Limite giornaliero raggiunto, impossibile aggiungere XP.")
    except ValueError:
        await update.message.reply_text("La quantità deve essere un numero intero.")

async def evolve(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS:
        await update.message.reply_text("❌ Solo un professore Pokémon (admin) può usare questo comando!")
        return

    args = " ".join(context.args)
    if "into" not in args:
        await update.message.reply_text("⚠️ Usa il formato: /evolve \"Charmander\" @Utente into \"Charmeleon\"")
        return

    before, after = args.split("into", 1)
    pokemon = before.strip()
    evoluzione = after.strip()

    await update.message.reply_text(
        f"✨ {pokemon} si sta evolvendo...\n"
        f"🎉 Complimenti! {pokemon} si è evoluto in {evoluzione}!"
    )

# ====== MAIN ======
def main():
    app = Application.builder().token(TOKEN).build()

    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.add_handler(CommandHandler("xp", xp))
    app.add_handler(CommandHandler("allxp", allxp))
    app.add_handler(CommandHandler("addxp", addxp))
    app.add_handler(CommandHandler("evolve", evolve))

    print("🤖 Bot avviato...")
    app.run_polling()

if __name__ == "__main__":
    main()
