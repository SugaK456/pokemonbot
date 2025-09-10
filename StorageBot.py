import json
from telegram import Update, User
from telegram.ext import Application, CommandHandler, ContextTypes

# ===== CONFIG =====
TOKEN = "8333353072:AAFLUg6C8DodNYit49HaOQETOYxuT7yTY_Y"   # <-- sostituisci con il tuo token BotFather
ADMIN_IDS = [7611462526, 7759152780, 496998947]
DATA_FILE = "storage.json"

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

def get_user_data(user: User):
    uid = str(user.id)
    if uid not in data:
        data[uid] = {
            "name": user.full_name,
            "compagni": [],
            "pc": [],
            "pokeball": {},
            "oggetti": {},
            "pietre": {},
            "cure": {}
        }
    return data[uid]

def add_to_category(user_data, category, item, qty=1):
    if category in ["compagni", "pc"]:
        user_data[category].append(item)
    else:
        if item in user_data[category]:
            user_data[category][item] += qty
        else:
            user_data[category][item] = qty

def remove_from_category(user_data, category, item):
    if category in ["compagni", "pc"]:
        if item in user_data[category]:
            user_data[category].remove(item)
    else:
        if item in user_data[category]:
            del user_data[category][item]

# ===== COMANDI USER =====
async def addpokemon_compagno(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Uso: /addpokemon_compagno Pikachu")
        return
    pokemon = " ".join(context.args)
    user_data = get_user_data(update.effective_user)
    add_to_category(user_data, "compagni", pokemon)
    save_data(data)
    await update.message.reply_text(f"✅ {pokemon} aggiunto ai tuoi compagni!")

async def addpokemon_pc(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Uso: /addpokemon_pc Bulbasaur")
        return
    pokemon = " ".join(context.args)
    user_data = get_user_data(update.effective_user)
    add_to_category(user_data, "pc", pokemon)
    save_data(data)
    await update.message.reply_text(f"✅ {pokemon} aggiunto al tuo PC Pokémon!")

async def additem(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if len(context.args) < 2:
        await update.message.reply_text("Uso: /additem Oggetto quantità")
        return
    item = " ".join(context.args[:-1])
    try:
        qty = int(context.args[-1])
    except ValueError:
        await update.message.reply_text("La quantità deve essere un numero.")
        return
    user_data = get_user_data(update.effective_user)
    if "ball" in item.lower():
        cat = "pokeball"
    elif "pietra" in item.lower():
        cat = "pietre"
    elif "pozione" in item.lower() or "cura" in item.lower():
        cat = "cure"
    else:
        cat = "oggetti"
    add_to_category(user_data, cat, item, qty)
    save_data(data)
    await update.message.reply_text(f"✅ {qty} {item} aggiunto al tuo inventario!")

async def move_to_pc(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Uso: /move_to_pc Pikachu")
        return
    pokemon = " ".join(context.args)
    user_data = get_user_data(update.effective_user)
    if pokemon in user_data["compagni"]:
        user_data["compagni"].remove(pokemon)
        user_data["pc"].append(pokemon)
        save_data(data)
        await update.message.reply_text(f"📦 {pokemon} spostato dai compagni al PC Pokémon.")
    else:
        await update.message.reply_text(f"⚠️ {pokemon} non è nei tuoi compagni.")

async def move_to_party(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Uso: /move_to_party Bulbasaur")
        return
    pokemon = " ".join(context.args)
    user_data = get_user_data(update.effective_user)
    if pokemon in user_data["pc"]:
        user_data["pc"].remove(pokemon)
        user_data["compagni"].append(pokemon)
        save_data(data)
        await update.message.reply_text(f"👥 {pokemon} spostato dal PC ai tuoi compagni.")
    else:
        await update.message.reply_text(f"⚠️ {pokemon} non è nel tuo PC Pokémon.")

async def mystorage(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_data = get_user_data(update.effective_user)
    msg = f"📦 Inventario di {user_data['name']}:\n\n"
    msg += "Compagni Pokémon:\n" + "\n".join(user_data["compagni"]) + "\n\n" if user_data["compagni"] else "Compagni Pokémon: nessuno\n\n"
    msg += "Pokémon nell'Allevamento:\n" + "\n".join(user_data["pc"]) + "\n\n" if user_data["pc"] else "Pokémon nell'Allevamento: nessuno\n\n"
    msg += "Pokéball:\n" + "\n".join([f"- {k} x{v}" for k,v in user_data["pokeball"].items()]) + "\n\n" if user_data["pokeball"] else "Pokéball: nessuna\n\n"
    msg += "Oggetti:\n" + "\n".join([f"- {k} x{v}" for k,v in user_data["oggetti"].items()]) + "\n\n" if user_data["oggetti"] else "Oggetti: nessuno\n\n"
    msg += "Pietre:\n" + "\n".join([f"- {k} x{v}" for k,v in user_data["pietre"].items()]) + "\n\n" if user_data["pietre"] else "Pietre: nessuna\n\n"
    msg += "Cure:\n" + "\n".join([f"- {k} x{v}" for k,v in user_data["cure"].items()]) + "\n\n" if user_data["cure"] else "Cure: nessuna\n\n"
    await update.message.reply_text(msg)

# ===== COMANDI ADMIN =====
async def removeitem(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS:
        await update.message.reply_text("❌ Solo gli admin possono rimuovere oggetti!")
        return
    if len(context.args) < 2:
        await update.message.reply_text("Uso: /removeitem Oggetto @utente")
        return
    item = " ".join(context.args[:-1])
    if update.message.reply_to_message:
        target = update.message.reply_to_message.from_user
    else:
        target = update.message.entities[1].user if len(update.message.entities) > 1 else None
    if not target:
        await update.message.reply_text("⚠️ Devi rispondere a un utente o menzionarlo con @.")
        return
    user_data = get_user_data(target)
    for cat in ["pokeball", "oggetti", "pietre", "cure"]:
        if item in user_data[cat]:
            remove_from_category(user_data, cat, item)
            save_data(data)
            await update.message.reply_text(f"🗑️ Rimosso {item} dall'inventario di {user_data['name']}")
            return
    await update.message.reply_text(f"⚠️ {item} non trovato nell'inventario di {user_data['name']}")

async def removepokemon(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS:
        await update.message.reply_text("❌ Solo gli admin possono rimuovere Pokémon!")
        return
    if len(context.args) < 2:
        await update.message.reply_text("Uso: /removepokemon NomePokemon @utente")
        return
    pokemon = " ".join(context.args[:-1])
    if update.message.reply_to_message:
        target = update.message.reply_to_message.from_user
    else:
        target = update.message.entities[1].user if len(update.message.entities) > 1 else None
    if not target:
        await update.message.reply_text("⚠️ Devi rispondere a un utente o menzionarlo con @.")
        return
    user_data = get_user_data(target)
    if pokemon in user_data["compagni"]:
        user_data["compagni"].remove(pokemon)
    elif pokemon in user_data["pc"]:
        user_data["pc"].remove(pokemon)
    else:
        await update.message.reply_text(f"⚠️ {pokemon} non trovato nei Pokémon di {user_data['name']}")
        return
    save_data(data)
    await update.message.reply_text(f"🗑️ Rimosso {pokemon} dai Pokémon di {user_data['name']}")

async def admin_addpokemon_compagno(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS:
        await update.message.reply_text("❌ Solo gli admin possono aggiungere Pokémon agli altri!")
        return
    if len(context.args) < 2:
        await update.message.reply_text("Uso: /admin_addpokemon_compagno NomePokemon @utente")
        return
    pokemon = " ".join(context.args[:-1])
    target = update.message.reply_to_message.from_user if update.message.reply_to_message else None
    if not target:
        await update.message.reply_text("⚠️ Devi rispondere a un utente o menzionarlo con @.")
        return
    user_data = get_user_data(target)
    add_to_category(user_data, "compagni", pokemon)
    save_data(data)
    await update.message.reply_text(f"✅ {pokemon} aggiunto ai compagni di {user_data['name']}")

async def admin_addpokemon_pc(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS:
        await update.message.reply_text("❌ Solo gli admin possono aggiungere Pokémon agli altri!")
        return
    if len(context.args) < 2:
        await update.message.reply_text("Uso: /admin_addpokemon_pc NomePokemon @utente")
        return
    pokemon = " ".join(context.args[:-1])
    target = update.message.reply_to_message.from_user if update.message.reply_to_message else None
    if not target:
        await update.message.reply_text("⚠️ Devi rispondere a un utente o menzionarlo con @.")
        return
    user_data = get_user_data(target)
    add_to_category(user_data, "pc", pokemon)
    save_data(data)
    await update.message.reply_text(f"✅ {pokemon} aggiunto al PC di {user_data['name']}")

async def admin_additem(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS:
        await update.message.reply_text("❌ Solo gli admin possono aggiungere oggetti agli altri!")
        return
    if len(context.args) < 3:
        await update.message.reply_text("Uso: /admin_additem Oggetto quantità @utente")
        return
    item = " ".join(context.args[:-1])
    try:
        qty = int(context.args[-1])
    except ValueError:
        await update.message.reply_text("La quantità deve essere un numero.")
        return
    target = update.message.reply_to_message.from_user if update.message.reply_to_message else None
    if not target:
        await update.message.reply_text("⚠️ Devi rispondere a un utente o menzionarlo con @.")
        return
    user_data = get_user_data(target)
    if "ball" in item.lower():
        cat = "pokeball"
    elif "pietra" in item.lower():
        cat = "pietre"
    elif "pozione" in item.lower() or "cura" in item.lower():
        cat = "cure"
    else:
        cat = "oggetti"
    add_to_category(user_data, cat, item, qty)
    save_data(data)
    await update.message.reply_text(f"✅ {qty} {item} aggiunto all'inventario di {user_data['name']}")

# ===== MAIN =====
def main():
    app = Application.builder().token(TOKEN).build()

    # User commands
    app.add_handler(CommandHandler("addpokemon_compagno", addpokemon_compagno))
    app.add_handler(CommandHandler("addpokemon_pc", addpokemon_pc))
    app.add_handler(CommandHandler("additem", additem))
    app.add_handler(CommandHandler("move_to_pc", move_to_pc))
    app.add_handler(CommandHandler("move_to_party", move_to_party))
    app.add_handler(CommandHandler("mystorage", mystorage))

    # Admin commands
    app.add_handler(CommandHandler("removeitem", removeitem))
    app.add_handler(CommandHandler("removepokemon", removepokemon))
    app.add_handler(CommandHandler("admin_addpokemon_compagno", admin_addpokemon_compagno))
    app.add_handler(CommandHandler("admin_addpokemon_pc", admin_addpokemon_pc))
    app.add_handler(CommandHandler("admin_additem", admin_additem))

    print("🤖 Storage Bot avviato...")
    app.run_polling()

if __name__ == "__main__":
    main()
