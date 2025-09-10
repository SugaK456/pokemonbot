import json
import random
import datetime
from telegram import Update, User
from telegram.ext import Application, CommandHandler, MessageHandler, ContextTypes, filters

# ===== CONFIG =====
TOKEN = "7566789904:AAGZllDre3G4wW7fJANRaMNQEQCAHJJ59IY"  # <-- sostituisci con il token valido
ADMIN_IDS = [7611462526, 7759152780]
DATA_FILE = "eggs.json"

# ===== UOVA DEFINIZIONE =====
EGG_TYPES = {
    "Comune": {
        "rate": 0.50, "steps": 100, "time_h": 4,
        "pool": ["Pidgey", "Rattata", "Caterpie", "Weedle", "Zubat"]
    },
    "Raro": {
        "rate": 0.30, "steps": 150, "time_h": 4,
        "pool": ["Yanma", "Gastly", "Zorua", "Slowpoke", "Tynamo"]
    },
    "Epico": {
        "rate": 0.15, "steps": 300, "time_h": 4,
        "pool": ["Evee", "Feebas", "Togepi", "Riolu", "Happiny"]
    },
    "Leggendario": {
        "rate": 0.05, "steps": 500, "time_h": 4,
        "pool": ["Larvitar", "Gible", "Deino", "Beldum", "Dratini"]
    }
}

# ===== STORAGE =====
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

# ===== FUNZIONI DI SUPPORTO =====
def get_user(user: User):
    uid = str(user.id)
    if uid not in data:
        data[uid] = {"name": user.full_name, "username": user.username, "eggs": []}
    return data[uid]

def random_egg():
    r = random.random()
    cumulative = 0
    for egg_type, info in EGG_TYPES.items():
        cumulative += info["rate"]
        if r <= cumulative:
            return egg_type
    return "Comune"

def check_hatch(egg):
    now = datetime.datetime.now()
    start_time = datetime.datetime.fromisoformat(egg["time"])
    hours_passed = (now - start_time).total_seconds() / 3600
    return egg["steps"] >= egg["required_steps"] and hours_passed >= egg["required_hours"]

async def resolve_target(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Trova l'utente target da reply, menzione o @username (anche se non ha mai scritto)."""
    # 1. Se comando in reply
    if update.message.reply_to_message:
        return update.message.reply_to_message.from_user

    # 2. Se primo argomento è @username
    if context.args and context.args[0].startswith("@"):
        username = context.args[0][1:]
        try:
            member = await context.bot.get_chat_member(update.effective_chat.id, username)
            return member.user
        except Exception:
            return None

    # 3. Se text_mention
    if update.message.entities:
        for ent in update.message.entities:
            if ent.type == "text_mention" and ent.user:
                return ent.user

    return None

# ===== HANDLERS =====
async def giveegg(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS:
        await update.message.reply_text("❌ Solo un professore Pokémon (admin) può dare uova!")
        return

    target = await resolve_target(update, context)
    if not target:
        await update.message.reply_text("⚠️ Devi menzionare qualcuno, rispondere a un messaggio o usare @username.")
        return

    egg_type = random_egg()
    pool = EGG_TYPES[egg_type]["pool"]

    egg = {
        "rarity": egg_type,
        "pokemon": None,
        "steps": 0,
        "required_steps": EGG_TYPES[egg_type]["steps"],
        "required_hours": EGG_TYPES[egg_type]["time_h"],
        "time": datetime.datetime.now().isoformat(),
        "pool": pool
    }

    user_data = get_user(target)
    user_data["username"] = getattr(target, "username", None)
    user_data["eggs"].append(egg)
    save_data(data)

    await update.message.reply_text(
        f"🥚 {target.first_name} ha ricevuto un uovo {egg_type}!\n"
        f"Ci vorranno {egg['required_steps']} passi e {egg['required_hours']} ore per schiuderlo."
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.text:
        return

    if len(update.message.text) < 30:
        return

    user_data = get_user(update.effective_user)
    changed = False

    for egg in user_data["eggs"]:
        if egg["pokemon"] is None:
            egg["steps"] += 1
            if check_hatch(egg):
                pokemon = random.choice(egg["pool"])
                egg["pokemon"] = pokemon
                await update.message.reply_text(
                    f"🥚 L’uovo di {update.effective_user.first_name} si muove...\n"
                    f"✨ Congratulazioni! È nato {pokemon}!"
                )
            changed = True

    if changed:
        save_data(data)

async def myeggs(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_data = get_user(update.effective_user)
    if not user_data["eggs"]:
        await update.message.reply_text("Non hai nessun uovo.")
        return

    msg = "🥚 Le tue uova:\n"
    for i, egg in enumerate(user_data["eggs"], 1):
        if egg["pokemon"]:
            msg += f"{i}. {egg['rarity']} – Schiuso: {egg['pokemon']}\n"
        else:
            start_time = datetime.datetime.fromisoformat(egg["time"])
            hours_passed = (datetime.datetime.now() - start_time).total_seconds() / 3600
            msg += (f"{i}. {egg['rarity']} – {egg['steps']}/{egg['required_steps']} passi, "
                    f"{hours_passed:.1f}/{egg['required_hours']}h\n")
    await update.message.reply_text(msg)

async def allembrioni(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS:
        await update.message.reply_text("❌ Solo gli admin possono vedere tutte le uova!")
        return

    msg = "📊 Tutte le uova registrate:\n"
    for uid, info in data.items():
        msg += f"👤 {info['name']}:\n"
        for egg in info["eggs"]:
            if egg["pokemon"]:
                msg += f"  - {egg['rarity']} (schiuso: {egg['pokemon']})\n"
            else:
                msg += f"  - {egg['rarity']} (passi: {egg['steps']}/{egg['required_steps']})\n"
    await update.message.reply_text(msg)

async def hatch(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS:
        await update.message.reply_text("❌ Solo gli admin possono forzare una schiusa!")
        return

    target = await resolve_target(update, context)
    if not target:
        await update.message.reply_text("⚠️ Devi menzionare qualcuno, rispondere a un messaggio o usare @username.")
        return

    user_data = get_user(target)
    for egg in user_data["eggs"]:
        if egg["pokemon"] is None:
            pokemon = random.choice(egg["pool"])
            egg["pokemon"] = pokemon
            save_data(data)
            await update.message.reply_text(
                f"🥚 L’uovo di {target.first_name} si apre...\n"
                f"🎉 È nato {pokemon}!"
            )
            return

    await update.message.reply_text(f"{target.first_name} non ha uova non schiuse.")

# ===== MAIN =====
def main():
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("giveegg", giveegg))
    app.add_handler(CommandHandler("myeggs", myeggs))
    app.add_handler(CommandHandler("allembrioni", allembrioni))
    app.add_handler(CommandHandler("hatch", hatch))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("🤖 Bot delle Uova avviato...")
    app.run_polling()

if __name__ == "__main__":
    main()
