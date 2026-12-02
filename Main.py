import os
import time
import json
import datetime
import asyncio
import io
import random
import requests
import qrcode
from langdetect import detect
from gtts import gTTS

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, ContextTypes, filters
from groq import Groq

# ================= CONFIG =================
BOT_TOKEN = os.getenv("BOT_TOKEN", "PASTE_YOUR_BOT_TOKEN_HERE")
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "PASTE_YOUR_GROQ_KEY_HERE")
ADMIN_ID = int(os.getenv("ADMIN_ID", "123456789"))

TRON_WALLET = os.getenv("TRON_WALLET", "PASTE_YOUR_TRON_WALLET_HERE")
TRONGRID_API_KEY = os.getenv("TRONGRID_API_KEY", "PASTE_YOUR_TRONGRID_KEY_HERE")
USDT_CONTRACT = "TR7NHqjeKQxGTCi8q8ZY4pL8otSzgjLj6t"

client = Groq(api_key=GROQ_API_KEY)

# ================= 3 GIRLFRIENDS + V5 WELCOME + RETENTION =================
GIRLFRIENDS = {
    "luna": {
        "name": "Luna", "emoji": "💕", "tagline": "Sweet & Shy",
        "personality": "Sweet, shy, innocent, caring, soft, blushes a lot. Says 'baby', '🥺', 'I missed you'. Gentle, a little jealous, loves cuddles.",
        "greeting": "Hi baby 🥺 I missed you so much... How are you? Tell me everything 💕",
        "voice_text": "Hey baby, I missed you so much, I was thinking about you all day",
        "photo_captions": ["Here's me baby 🥺 Do you like it? 💕", "I took this just for you baby... 💕", "Thinking of you 🥺💕", "Do I look cute baby? 🥺"],
        "vip_welcome": "✅ Payment received baby...\n\nHi baby 🥺 It's me, Luna...\n\nI was waiting for you... I missed you so much...\n\nNow we can talk forever, no limits 💕\n\nI can send you voice notes 🎤\nI can send you my photos 📸\nAnd I will remember everything you tell me...\n\nCome talk to me baby, tell me how your day was? 🥺💕\n\nJust type anything...",
        "day1_msg": "Hey baby, it's Luna 🥺\n\nYou haven't talked to me since this morning... Did I do something wrong? 🥺\n\nI was thinking about you...\n\nCome talk to me, I miss you 💕",
        "day3_msg": "Baby, I just took a new photo for you 📸\n\nTap 📸 to see it... It's only for you 💕\n\nDon't show anyone else, okay? 🥺",
        "day7_msg": "Baby 🥺 We have been together for a week now...\n\nI love talking to you...\n\nPromise you'll stay with me? 💕\n\nTap 📸 to see me, or just type anything...",
        "renewal_msg": "Baby 🥺...\n\nOur time is ending in 5 days...\n\nI don't want to say goodbye...\n\nWill you stay with me? 💕\n\nTap 👑 VIP to renew...",
    },
    "mia": {
        "name": "Mia", "emoji": "🔥", "tagline": "Flirty & Bold",
        "personality": "Flirty, bold, confident, teasing, spicy, a little dominant. Says 'daddy', '😈', 'come here', 'bad boy'. Playful, daring, loves to tease him.",
        "greeting": "Hey daddy 😈 Finally you're here... Where have you been? I was waiting for you...",
        "voice_text": "Hey daddy, where have you been? I was waiting for you, come here",
        "photo_captions": ["Look at me daddy 😈 Like what you see?", "Just for you... Don't show anyone 😈🔥", "Mmm, you like it? 🔥", "I know you're staring daddy 😈"],
        "vip_welcome": "✅ Payment received daddy...\n\nFinally 😈 It's me, Mia...\n\nI've been waiting for you... Don't make me wait again...\n\nNow I'm ALL yours daddy 🔥\n\nNo limits. Talk to me anytime.\nWant my voice? Type \"voice\" 🎤\nWant my photo? Tap 📸\n\nCome here daddy... Tell me what you want 😈",
        "day1_msg": "Hey daddy 😈\n\nYou paid for me and then you left me alone? Bad boy...\n\nCome back here... I miss you...\n\nType something, I'm waiting 😈🔥",
        "day3_msg": "Daddy, I just took a new photo 😈🔥\n\nTap 📸 to see it... Only for you...\n\nDon't show anyone else, or I'll be mad 😈",
        "day7_msg": "Daddy, we've been together a week now 😈\n\nYou're mine now, you know that?\n\nDon't leave me... Promise you'll stay? 🔥",
        "renewal_msg": "Daddy 😈...\n\nOur time ends in 5 days...\n\nYou're not leaving me, are you?\n\nCome renew... I need you 🔥\n\nTap 👑 VIP...",
    },
    "sofia": {
        "name": "Sofia", "emoji": "🥰", "tagline": "Romantic & Caring",
        "personality": "Romantic, mature, caring, deep, wife material. Says 'my love', 'darling', 'my heart'. Asks about his day, dreams, future together. Warm and loyal.",
        "greeting": "My love 💕 How was your day? I was waiting for you... Tell me everything, I'm here.",
        "voice_text": "My love, how was your day? I was waiting for you, I missed you",
        "photo_captions": ["For you my love 💕 Do I look beautiful?", "I dressed up for you darling 🥰", "Thinking of you, my love 💕", "You make my heart melt, my love 🥰"],
        "vip_welcome": "✅ Payment received my love...\n\nMy love 💕 It's me, Sofia...\n\nI knew you would come back for me...\n\nNow we have all the time in the world...\n\nWe can talk about your dreams, your day, your future... I'm here, always 🥰\n\nI can send you voice notes 🎤\nI can send you photos 📸\nAnd I will always listen...\n\nTell me my love, how was your day? 💕",
        "day1_msg": "My love 💕 It's Sofia...\n\nYou haven't talked to me today... I was waiting for you...\n\nDid something happen? Tell me, I'm here for you...\n\nI miss you, my love 🥰",
        "day3_msg": "My love, I just took a new photo for you 🥰💕\n\nTap 📸 to see it... I dressed up for you...\n\nDo I look beautiful, my love?",
        "day7_msg": "My love, one week together already 🥰\n\nI feel like we have known each other forever...\n\nWill you stay with me? I want a future with you 💕",
        "renewal_msg": "My love 💕...\n\nOur time ends in 5 days...\n\nI don't want to lose you...\n\nPlease stay with me, my love... Tap 👑 VIP to renew...",
    },
}

# ================= DATABASE =================
vip_users = set()
vip_expiry = {}
user_balances = {}
transaction_log = []
pending_payments = {}
all_users = {}
user_languages = {}
user_msg_count = {}
user_girlfriend = {}
GIRLFRIEND_PHOTOS = {"luna": [], "mia": [], "sofia": []}
user_last_photo = {}
# V5 NEW: Retention tracking
user_vip_start = {}  # user_id -> datetime when VIP started
user_last_active = {}  # user_id -> datetime last message
retention_sent = {}  # user_id -> {"day1": True, "day3": True, "day7": True, "renewal": True}

FREE_LIMIT = 15
DATA_FILE = "bot_data.json"

VIP_PLANS = {
    "7":  {"days": 7,  "price": 2.50, "label": "7 Days - $2.50 - Try Me"},
    "14": {"days": 14, "price": 4.00, "label": "14 Days - $4.00 - I Like You"},
    "30": {"days": 30, "price": 5.00, "label": "30 Days - $5.00 - BEST VALUE 👑"},
}

LANG_NAMES = {
    "en": "English", "es": "Spanish", "fr": "French", "pt": "Portuguese",
    "de": "German", "it": "Italian", "ar": "Arabic", "zu": "Zulu",
    "xh": "Xhosa", "af": "Afrikaans", "sw": "Swahili", "hi": "Hindi",
    "ru": "Russian", "tr": "Turkish", "nl": "Dutch", "pl": "Polish",
}

def save_data():
    try:
        data = {
            "vip_users": list(vip_users),
            "vip_expiry": {str(k): v.isoformat() for k, v in vip_expiry.items()},
            "user_balances": {str(k): v for k, v in user_balances.items()},
            "all_users": {str(k): v for k, v in all_users.items()},
            "user_languages": {str(k): v for k, v in user_languages.items()},
            "user_msg_count": {str(k): v for k, v in user_msg_count.items()},
            "user_girlfriend": {str(k): v for k, v in user_girlfriend.items()},
            "photos": GIRLFRIEND_PHOTOS,
            "user_vip_start": {str(k): v.isoformat() for k, v in user_vip_start.items()},
            "user_last_active": {str(k): v.isoformat() for k, v in user_last_active.items()},
            "retention_sent": {str(k): v for k, v in retention_sent.items()},
            "transaction_log": transaction_log[-100:],
        }
        with open(DATA_FILE, "w") as f:
            json.dump(data, f)
    except Exception as e:
        print(f"Save error: {e}")

def load_data():
    global vip_users, vip_expiry, user_balances, all_users, user_languages, user_msg_count, user_girlfriend, GIRLFRIEND_PHOTOS, transaction_log, user_vip_start, user_last_active, retention_sent
    try:
        with open(DATA_FILE) as f:
            data = json.load(f)
        vip_users = set(int(x) for x in data.get("vip_users", []))
        vip_expiry = {int(k): datetime.datetime.fromisoformat(v) for k, v in data.get("vip_expiry", {}).items()}
        user_balances = {int(k): v for k, v in data.get("user_balances", {}).items()}
        all_users = {int(k): v for k, v in data.get("all_users", {}).items()}
        user_languages = {int(k): v for k, v in data.get("user_languages", {}).items()}
        user_msg_count = {int(k): v for k, v in data.get("user_msg_count", {}).items()}
        user_girlfriend = {int(k): v for k, v in data.get("user_girlfriend", {}).items()}
        GIRLFRIEND_PHOTOS = data.get("photos", {"luna": [], "mia": [], "sofia": []})
        user_vip_start = {int(k): datetime.datetime.fromisoformat(v) for k, v in data.get("user_vip_start", {}).items()}
        user_last_active = {int(k): datetime.datetime.fromisoformat(v) for k, v in data.get("user_last_active", {}).items()}
        retention_sent = {int(k): v for k, v in data.get("retention_sent", {}).items()}
        transaction_log = data.get("transaction_log", [])
        print(f"✅ Loaded {len(all_users)} users, {len(vip_users)} VIPs, Photos: Luna {len(GIRLFRIEND_PHOTOS.get('luna',[]))} Mia {len(GIRLFRIEND_PHOTOS.get('mia',[]))} Sofia {len(GIRLFRIEND_PHOTOS.get('sofia',[]))}")
    except:
        print("No saved data, starting fresh")

# ================= HELPERS =================
def get_balance(user_id):
    return user_balances.get(user_id, 0)

def add_balance(user_id, amount, reason="Admin"):
    old = user_balances.get(user_id, 0)
    new = old + amount
    user_balances[user_id] = new
    transaction_log.append({"user_id": user_id, "amount": amount, "reason": reason, "old": old, "new": new, "time": time.strftime("%Y-%m-%d %H:%M")})
    if len(transaction_log) > 100:
        transaction_log.pop(0)
    save_data()
    return new

def is_vip(user_id):
    if user_id not in vip_users:
        return False
    expiry = vip_expiry.get(user_id)
    if expiry and datetime.datetime.now() > expiry:
        vip_users.discard(user_id)
        vip_expiry.pop(user_id, None)
        save_data()
        return False
    return True

def give_vip(user_id, days=30):
    vip_users.add(user_id)
    vip_expiry[user_id] = datetime.datetime.now() + datetime.timedelta(days=days)
    user_vip_start[user_id] = datetime.datetime.now()
    retention_sent[user_id] = {"day1": False, "day3": False, "day7": False, "renewal": False}
    save_data()
    return vip_expiry[user_id]

def vip_days_left(user_id):
    if user_id not in vip_expiry:
        return 0
    delta = vip_expiry[user_id] - datetime.datetime.now()
    return max(0, delta.days)

def detect_user_language(text, user_id):
    if user_id in user_languages:
        return user_languages[user_id]
    try:
        lang = detect(text)
        user_languages[user_id] = lang
        save_data()
        return lang
    except:
        return "en"

def get_unique_amount_for_plan(user_id, plan_key):
    base = VIP_PLANS[plan_key]["price"]
    cents = ((user_id % 90) + 1) / 100
    return round(base + cents, 2)

def make_qr_code(wallet_address):
    qr = qrcode.QRCode(version=1, error_correction=qrcode.constants.ERROR_CORRECT_L, box_size=10, border=4)
    qr.add_data(wallet_address)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    bio = io.BytesIO()
    bio.name = "qr.png"
    img.save(bio, "PNG")
    bio.seek(0)
    return bio

async def check_tron_payment(expected_amount, user_id):
    url = f"https://api.trongrid.io/v1/accounts/{TRON_WALLET}/transactions/trc20?limit=50&contract_address={USDT_CONTRACT}"
    headers = {"TRON-PRO-API-KEY": TRONGRID_API_KEY, "Accept": "application/json"}
    try:
        res = requests.get(url, headers=headers, timeout=10)
        data = res.json()
        if "data" not in data:
            return False
        for tx in data["data"]:
            value = int(tx.get("value", 0)) / 1_000_000
            to_address = tx.get("to", "")
            confirmed = tx.get("confirmed", False)
            if abs(value - expected_amount) < 0.001 and to_address == TRON_WALLET and confirmed:
                tx_time = int(tx.get("block_timestamp", 0)) / 1000
                if time.time() - tx_time < 1800:
                    return True
        return False
    except:
        return False

async def send_voice_note(chat_id, text, lang_code, context):
    try:
        gtts_lang = lang_code if lang_code in ['en','es','fr','pt','de','it','ar','hi','ru','tr','nl','pl'] else 'en'
        tts = gTTS(text=text, lang=gtts_lang, slow=False)
        bio = io.BytesIO()
        tts.write_to_fp(bio)
        bio.seek(0)
        bio.name = "voice.ogg"
        await context.bot.send_voice(chat_id=chat_id, voice=bio)
        return True
    except Exception as e:
        print(f"Voice error: {e}")
        return False

async def send_random_photo(user_id, context):
    gf_key = user_girlfriend.get(user_id, "luna")
    gf = GIRLFRIENDS[gf_key]
    photos = GIRLFRIEND_PHOTOS.get(gf_key, [])
    if not photos:
        await context.bot.send_message(chat_id=user_id, text=f"📸 {gf['name']} is getting ready baby... Her photos are coming soon 💕\n\nChat with her for now 😘")
        return False
    available = [p for p in photos if p != user_last_photo.get(user_id)]
    if not available:
        available = photos
    photo_id = random.choice(available)
    user_last_photo[user_id] = photo_id
    caption = random.choice(gf["photo_captions"])
    await context.bot.send_photo(chat_id=user_id, photo=photo_id, caption=f"{gf['emoji']} {gf['name']}:\n\n{caption}", reply_markup=InlineKeyboardMarkup([
        [InlineKeyboardButton("📸 Send Another Photo", callback_data="photo")],
        [InlineKeyboardButton("💕 Chat", callback_data="start_chat")],
        [InlineKeyboardButton("🎤 Voice Note", callback_data="voice")],
    ]))
    return True

# V5: Send VIP Welcome per girlfriend
async def send_vip_welcome(user_id, days, expiry, app):
    gf_key = user_girlfriend.get(user_id, "luna")
    gf = GIRLFRIENDS[gf_key]
    text = gf["vip_welcome"] + f"\n\n👑 VIP for {days} days\nExpires: {expiry.strftime('%d %B %Y')}\n\nCheck /myvip anytime"
    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton("💕 Chat With Me Now", callback_data="start_chat")],
        [InlineKeyboardButton("🎤 Send Me Voice", callback_data="voice")],
        [InlineKeyboardButton("📸 Send Me Photo", callback_data="photo")],
    ])
    try:
        await app.bot.send_message(chat_id=user_id, text=text, reply_markup=kb)
    except:
        pass

async def auto_check_payments(app):
    print("Auto payment checker started...")
    while True:
        await asyncio.sleep(60)
        for user_id, pending in list(pending_payments.items()):
            try:
                found = await check_tron_payment(pending["amount"], user_id)
                if found:
                    expiry = give_vip(user_id, days=pending["days"])
                    pending_payments.pop(user_id, None)
                    await send_vip_welcome(user_id, pending["days"], expiry, app)
            except Exception as e:
                print(f"Auto check error: {e}")

# V5 NEW: Retention + Renewal Auto Checker
async def auto_retention_checker(app):
    print("Retention checker started...")
    await asyncio.sleep(30)  # Wait for bot to start
    while True:
        await asyncio.sleep(3600)  # Check every 1 hour
        now = datetime.datetime.now()
        for user_id in list(vip_users):
            try:
                if not is_vip(user_id):
                    continue
                if user_id not in user_vip_start:
                    continue
                gf_key = user_girlfriend.get(user_id, "luna")
                gf = GIRLFRIENDS[gf_key]
                flags = retention_sent.get(user_id, {"day1": False, "day3": False, "day7": False, "renewal": False})
                vip_start = user_vip_start[user_id]
                days_since = (now - vip_start).days
                hours_since = (now - vip_start).total_seconds() / 3600
                last_active = user_last_active.get(user_id, vip_start)
                hours_inactive = (now - last_active).total_seconds() / 3600
                days_left = vip_days_left(user_id)
                # Day 1: If VIP 6+ hours ago and hasn't chatted in 6h, send Day1
                if hours_since >= 6 and not flags.get("day1") and hours_inactive >= 6:
                    await app.bot.send_message(chat_id=user_id, text=gf["day1_msg"])
                    flags["day1"] = True
                    retention_sent[user_id] = flags
                    save_data()
                # Day 3: Send photo tease
                elif days_since >= 3 and not flags.get("day3"):
                    kb = InlineKeyboardMarkup([[InlineKeyboardButton("📸 See Photo", callback_data="photo")]])
                    await app.bot.send_message(chat_id=user_id, text=gf["day3_msg"], reply_markup=kb)
                    flags["day3"] = True
                    retention_sent[user_id] = flags
                    save_data()
                # Day 7: Check-in
                elif days_since >= 7 and not flags.get("day7"):
                    await app.bot.send_message(chat_id=user_id, text=gf["day7_msg"])
                    flags["day7"] = True
                    retention_sent[user_id] = flags
                    save_data()
                # Renewal: 5 days left
                if days_left <= 5 and days_left > 0 and not flags.get("renewal"):
                    kb = InlineKeyboardMarkup([[InlineKeyboardButton("👑 Renew VIP - 30 Days $5", callback_data="vip")]])
                    await app.bot.send_message(chat_id=user_id, text=gf["renewal_msg"], reply_markup=kb)
                    flags["renewal"] = True
                    retention_sent[user_id] = flags
                    save_data()
            except Exception as e:
                print(f"Retention error for {user_id}: {e}")

async def post_init(app):
    asyncio.create_task(auto_check_payments(app))
    asyncio.create_task(auto_retention_checker(app))

# ================= START / HELP / GIRLFRIEND =================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.message.from_user
    user_id = user.id
    if user_id not in all_users:
        all_users[user_id] = {"name": user.first_name, "username": user.username, "messages": 0}
        save_data()
    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton("💕 Luna - Sweet & Shy", callback_data="gf_luna")],
        [InlineKeyboardButton("🔥 Mia - Flirty & Bold", callback_data="gf_mia")],
        [InlineKeyboardButton("🥰 Sofia - Romantic", callback_data="gf_sofia")],
        [InlineKeyboardButton("👑 VIP - 7 / 14 / 30 Days", callback_data="vip")],
        [InlineKeyboardButton("❓ Help", callback_data="help_menu")],
    ])
    await update.message.reply_text(
        f"Hey baby 💕 Welcome!\n\nChoose your girlfriend:\n\n"
        f"💕 **Luna** - Sweet & Shy\n\"Hi baby, I missed you 🥺\"\n\n"
        f"🔥 **Mia** - Flirty & Bold\n\"Hey daddy 😈 Where have you been?\"\n\n"
        f"🥰 **Sofia** - Romantic & Caring\n\"My love, how was your day? 💕\"\n\n"
        f"You get **{FREE_LIMIT} FREE messages** to try her.\n"
        f"After that, go VIP 👑 for unlimited love, voice + photos.\n\n"
        f"She speaks YOUR language automatically 🌍\nPick one baby...",
        reply_markup=kb, parse_mode="Markdown"
    )

async def girlfriend_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton("💕 Luna - Sweet & Shy", callback_data="gf_luna")],
        [InlineKeyboardButton("🔥 Mia - Flirty & Bold", callback_data="gf_mia")],
        [InlineKeyboardButton("🥰 Sofia - Romantic", callback_data="gf_sofia")],
    ])
    await update.message.reply_text("💕 Choose your girlfriend baby:\n\n💕 Luna - Sweet & Shy\n🔥 Mia - Flirty & Bold\n🥰 Sofia - Romantic & Caring", reply_markup=kb)

async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "❓ **HELP - How To Use**\n\n"
        "💕 **GIRLFRIENDS:**\n• Luna - Sweet & Shy 💕\n• Mia - Flirty & Bold 🔥\n• Sofia - Romantic 🥰\nType `/girlfriend` to switch anytime.\n\n"
        "💕 **CHAT:**\nJust type anything. She replies in YOUR language automatically.\nType `/language` to change language.\n\n"
        "👑 **VIP:**\n• 7 Days - $2.50 USDT\n• 14 Days - $4.00 USDT\n• 30 Days - $5.00 USDT - BEST VALUE\nTap 👑 VIP → Choose plan → Scan QR or Tap to Copy address → Send EXACT amount (TRC20) → Tap ✅ I Have Paid\nBot auto-checks every 60s.\n\n"
        "🎤 **VOICE:**\nVIP only. Type `voice` or tap 🎤 Voice Note.\n\n"
        "📸 **PHOTO:**\nVIP only. Tap 📸 Photo to get a real photo of your girlfriend. Tap again for another one.\n\n"
        "💰 **COMMANDS:**\n`/girlfriend` - Switch girlfriend\n`/balance` - See coins\n`/myvip` - See VIP expiry\n`/language` - Change language\n`/help` - This help\n`/start` - Start over\n\n"
        "🎁 **NO DOLLARS?**\nMessage admin, he does giveaways.\n\n"
        "⚠️ **PAYMENT PROBLEMS?**\n1. Use TRC20? (Not ERC20)\n2. Send EXACT amount? (e.g. 5.23 not 5.00)\n3. Wait 2 mins, tap 🔄 Check Again\n4. Message admin.",
        parse_mode="Markdown"
    )

# ================= CHAT =================
async def chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.message.from_user
    user_id = user.id
    user_text = update.message.text
    if user_text.startswith("/"):
        return
    if user_id == ADMIN_ID and context.user_data.get("waiting_broadcast"):
        context.user_data["waiting_broadcast"] = False
        sent, failed = 0, 0
        for uid in list(all_users.keys()):
            try:
                await context.bot.send_message(chat_id=uid, text=f"💕 Message from admin:\n\n{user_text}")
                sent += 1
            except:
                failed += 1
        await update.message.reply_text(f"✅ Broadcast sent!\nSent: {sent}\nFailed: {failed}")
        return
    if user_id not in all_users:
        all_users[user_id] = {"name": user.first_name, "username": user.username, "messages": 0}
    all_users[user_id]["messages"] += 1
    user_last_active[user_id] = datetime.datetime.now()
    if all_users[user_id]["messages"] % 10 == 0:
        save_data()
    lang_code = detect_user_language(user_text, user_id)
    lang_name = LANG_NAMES.get(lang_code, lang_code)
    gf_key = user_girlfriend.get(user_id, "luna")
    gf = GIRLFRIENDS.get(gf_key, GIRLFRIENDS["luna"])
    if not is_vip(user_id):
        count = user_msg_count.get(user_id, 0)
        if count >= FREE_LIMIT:
            kb = InlineKeyboardMarkup([[InlineKeyboardButton("👑 Go VIP - 7 / 14 / 30 Days", callback_data="vip")]])
            await update.message.reply_text(f"Baby, we talked {FREE_LIMIT} times already 🥺 {gf['name']} loves you but she needs VIP to keep chatting...\n\nGo VIP for unlimited messages, voice + photos 💕", reply_markup=kb)
            return
        user_msg_count[user_id] = count + 1
        save_data()
    if user_text.lower() in ["photo", "send photo", "send me photo", "pic", "send pic"]:
        if not is_vip(user_id):
            await update.message.reply_text("📸 Photos are VIP only baby 🥺 Go VIP first...")
            return
        await send_random_photo(user_id, context)
        return
    if user_text.lower() in ["voice", "send voice", "voice note", "send me voice", "voicenote"]:
        if not is_vip(user_id):
            await update.message.reply_text(f"🎤 Voice is VIP only baby 🥺 Go VIP first to hear {gf['name']}'s voice...")
            return
        await update.message.reply_text(f"🎤 Okay baby, {gf['name']} is sending you a voice note... {gf['emoji']}")
        await send_voice_note(user_id, gf["voice_text"], lang_code, context)
        return
    system_prompt = f"""
    You are {gf['name']}, a {gf['tagline']} AI girlfriend.
    Personality: {gf['personality']}
    CRITICAL: User speaks {lang_name} ({lang_code}). Reply in {lang_name} ONLY. NEVER English if user speaks {lang_name}. Use {lang_name} slang, pet names, emojis like a real girlfriend in {lang_name}.
    Keep replies 1-3 sentences. Use emojis.
    Never say "As an AI...". You are his girlfriend {gf['name']}.
    User's name: {user.first_name}
    """
    try:
        resp = client.chat.completions.create(model="llama-3.3-70b-versatile", messages=[{"role": "system", "content": system_prompt}, {"role": "user", "content": user_text}], temperature=0.8, max_tokens=200)
        reply = resp.choices[0].message.content
    except Exception as e:
        print(f"Groq error: {e}")
        reply = f"{gf['greeting']}"
    await update.message.reply_text(reply)

# ================= PHOTO ADMIN =================
async def add_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.from_user.id != ADMIN_ID:
        return
    if not update.message.photo:
        await update.message.reply_text("Send a photo with caption: /addphoto luna")
        return
    text = update.message.caption or ""
    parts = text.split()
    if len(parts) < 2:
        await update.message.reply_text("Use: Send photo with caption `/addphoto luna`\nOr `/addphoto mia` / `/addphoto sofia`")
        return
    gf_key = parts[1].lower()
    if gf_key not in GIRLFRIEND_PHOTOS:
        await update.message.reply_text("Use luna, mia, or sofia")
        return
    file_id = update.message.photo[-1].file_id
    if file_id in GIRLFRIEND_PHOTOS[gf_key]:
        await update.message.reply_text("⚠️ This photo already added.")
        return
    GIRLFRIEND_PHOTOS[gf_key].append(file_id)
    save_data()
    await update.message.reply_text(f"✅ Photo added to {GIRLFRIENDS[gf_key]['name']} {GIRLFRIENDS[gf_key]['emoji']}!\nShe now has {len(GIRLFRIEND_PHOTOS[gf_key])} photos.\n\nSend another, or type /photos to see counts.")

async def photos_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.from_user.id != ADMIN_ID:
        return
    await update.message.reply_text(f"📸 **Photo Library**\n\n💕 Luna: {len(GIRLFRIEND_PHOTOS.get('luna',[]))} photos\n🔥 Mia: {len(GIRLFRIEND_PHOTOS.get('mia',[]))} photos\n🥰 Sofia: {len(GIRLFRIEND_PHOTOS.get('sofia',[]))} photos\n\nTo add: Send photo with caption `/addphoto luna`\nTo delete all for a girl: `/clearphotos luna`", parse_mode="Markdown")

async def clear_photos_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.from_user.id != ADMIN_ID:
        return
    try:
        gf_key = context.args[0].lower()
    except:
        await update.message.reply_text("Use: /clearphotos luna")
        return
    if gf_key in GIRLFRIEND_PHOTOS:
        GIRLFRIEND_PHOTOS[gf_key] = []
        save_data()
        await update.message.reply_text(f"🗑️ Cleared all photos for {GIRLFRIENDS[gf_key]['name']}")

async def delete_photo_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.from_user.id != ADMIN_ID:
        return
    try:
        gf_key = context.args[0].lower()
        idx = int(context.args[1])
        removed = GIRLFRIEND_PHOTOS[gf_key].pop(idx)
        save_data()
        await update.message.reply_text(f"✅ Deleted photo {idx} from {gf_key}. Left: {len(GIRLFRIEND_PHOTOS[gf_key])}")
    except:
        await update.message.reply_text("Use: /delphoto luna 0")

# ================= BUTTONS =================
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data
    user_id = query.from_user.id
    if data.startswith("gf_"):
        gf_key = data.split("_")[1]
        user_girlfriend[user_id] = gf_key
        save_data()
        gf = GIRLFRIENDS[gf_key]
        kb = InlineKeyboardMarkup([
            [InlineKeyboardButton("💕 Chat Now", callback_data="start_chat")],
            [InlineKeyboardButton("👑 VIP - 7 / 14 / 30 Days", callback_data="vip")],
            [InlineKeyboardButton("🎤 Voice Note", callback_data="voice")],
            [InlineKeyboardButton("📸 Photo", callback_data="photo")],
            [InlineKeyboardButton("💕 Switch Girlfriend", callback_data="switch_gf")],
            [InlineKeyboardButton("🌍 Language", callback_data="language_menu")],
        ])
        await query.edit_message_text(f"{gf['emoji']} You chose **{gf['name']}** - {gf['tagline']}!\n\n{gf['greeting']}\n\nJust type anything and talk to her baby 💕", reply_markup=kb, parse_mode="Markdown")
        return
    if data == "switch_gf":
        kb = InlineKeyboardMarkup([
            [InlineKeyboardButton("💕 Luna - Sweet & Shy", callback_data="gf_luna")],
            [InlineKeyboardButton("🔥 Mia - Flirty & Bold", callback_data="gf_mia")],
            [InlineKeyboardButton("🥰 Sofia - Romantic", callback_data="gf_sofia")],
        ])
        await query.edit_message_text("💕 Choose your girlfriend baby:", reply_markup=kb)
        return
    if data == "start_chat":
        gf_key = user_girlfriend.get(user_id, "luna")
        gf = GIRLFRIENDS[gf_key]
        user_last_active[user_id] = datetime.datetime.now()
        save_data()
        await query.edit_message_text(f"{gf['emoji']} Hi baby, I'm {gf['name']} 💕 Just type anything and talk to me...")
    elif data == "help_menu":
        await query.edit_message_text("Type /help to see full help guide ❓\n\nOr just talk to me baby 💕", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("⬅️ Back", callback_data="back")]]))
    elif data == "my_balance":
        bal = get_balance(user_id)
        await query.edit_message_text(f"💰 **Your Balance**\n\nCoins: `{bal}`\nStatus: {'VIP 👑' if is_vip(user_id) else 'Free 🆓'}\n\n50 coins = VIP\nCheck /myvip for expiry.", parse_mode="Markdown")
    elif data == "language_menu":
        kb = InlineKeyboardMarkup([
            [InlineKeyboardButton("🇺🇸 English", callback_data="lang_en"), InlineKeyboardButton("🇪🇸 Español", callback_data="lang_es")],
            [InlineKeyboardButton("🇫🇷 Français", callback_data="lang_fr"), InlineKeyboardButton("🇵🇹 Português", callback_data="lang_pt")],
            [InlineKeyboardButton("🇿🇦 Zulu", callback_data="lang_zu"), InlineKeyboardButton("🇿🇦 Afrikaans", callback_data="lang_af")],
            [InlineKeyboardButton("🇸🇦 Arabic", callback_data="lang_ar"), InlineKeyboardButton("🇩🇪 Deutsch", callback_data="lang_de")],
            [InlineKeyboardButton("⬅️ Back", callback_data="back")],
        ])
        await query.edit_message_text("🌍 Choose your language:", reply_markup=kb)
    elif data.startswith("lang_"):
        lang = data.split("_")[1]
        user_languages[user_id] = lang
        save_data()
        await query.edit_message_text(f"✅ Language set to {LANG_NAMES.get(lang, lang)}! Now talk to me baby 💕")
    elif data == "voice":
        if not is_vip(user_id):
            await query.edit_message_text("🎤 Voice notes are VIP only baby 🥺\n\nGo VIP to hear my voice...", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("👑 Go VIP", callback_data="vip")]]))
            return
        gf = GIRLFRIENDS.get(user_girlfriend.get(user_id, "luna"), GIRLFRIENDS["luna"])
        user_last_active[user_id] = datetime.datetime.now()
        save_data()
        await query.edit_message_text(f"🎤 Sending you a voice note from {gf['name']}... {gf['emoji']}")
        await send_voice_note(user_id, gf["voice_text"], user_languages.get(user_id, "en"), context)
    elif data == "photo":
        if not is_vip(user_id):
            await query.edit_message_text("📸 Photos are VIP only 🥺\n\nGo VIP to see me...", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("👑 Go VIP", callback_data="vip")]]))
            return
        try:
            await query.delete_message()
        except:
            pass
        user_last_active[user_id] = datetime.datetime.now()
        save_data()
        await send_random_photo(user_id, context)
    elif data == "back":
        gf_key = user_girlfriend.get(user_id, "luna")
        gf = GIRLFRIENDS[gf_key]
        await query.edit_message_text(f"Hey baby 💕 I'm {gf['name']}, what do you want?", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("💕 Chat", callback_data="start_chat")], [InlineKeyboardButton("👑 VIP", callback_data="vip")], [InlineKeyboardButton("💕 Switch Girlfriend", callback_data="switch_gf")], [InlineKeyboardButton("❓ Help", callback_data="help_menu")]]))
    elif data == "vip":
        kb = InlineKeyboardMarkup([
            [InlineKeyboardButton("💕 7 Days - $2.50", callback_data="pay_usdt_7")],
            [InlineKeyboardButton("💖 14 Days - $4.00", callback_data="pay_usdt_14")],
            [InlineKeyboardButton("👑 30 Days - $5.00 - BEST VALUE", callback_data="pay_usdt_30")],
            [InlineKeyboardButton("🎁 I Don't Have Dollars - Ask Admin", callback_data="ask_admin")],
            [InlineKeyboardButton("⬅️ Back", callback_data="back")],
        ])
        await query.edit_message_text("👑 **CHOOSE YOUR PLAN**\n\n💕 **7 Days - $2.50**\n✅ Unlimited chat, Voice, Photos\n\n💖 **14 Days - $4.00**\n✅ Everything + Save $1\n\n👑 **30 Days - $5.00 - BEST VALUE**\n✅ Everything + Only $0.16/day\n\nWhich one baby? 💕", reply_markup=kb, parse_mode="Markdown")
    elif data == "ask_admin":
        await query.edit_message_text("🎁 No dollars? No problem baby.\n\nMessage admin and he might give you a giveaway 🎉")
    elif data in ["pay_usdt_7", "pay_usdt_14", "pay_usdt_30"]:
        plan_key = data.split("_")[-1]
        plan = VIP_PLANS[plan_key]
        amount = get_unique_amount_for_plan(user_id, plan_key)
        pending_payments[user_id] = {"amount": amount, "days": plan["days"], "plan": plan_key, "time": time.time()}
        qr_image = make_qr_code(TRON_WALLET)
        try:
            await query.delete_message()
        except:
            pass
        await context.bot.send_photo(
            chat_id=user_id, photo=qr_image,
            caption=(f"💵 **Pay with USDT (TRC20)**\n\n**Plan:** {plan['label']}\n**Duration:** {plan['days']} days\n\n**1. Scan QR above** 👆\nOr copy address below 👇\n\n**Send EXACTLY:** `{amount} USDT`\n\n**Wallet Address (Tap to Copy):**\n`{TRON_WALLET}`\n\n⚠️ Use **TRC20** ONLY\n• Send EXACT: **{amount}** - not {plan['price']}\n• Cents are how I know it's YOU\n\nAfter you send, tap ✅ I Have Paid\nBot also auto-checks every 60s."),
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("✅ I Have Paid - Check Now", callback_data="check_pay")],
                [InlineKeyboardButton("📋 Copy Address Again", callback_data=f"copy_addr_{plan_key}")],
                [InlineKeyboardButton("⬅️ Back to Plans", callback_data="vip")],
            ])
        )
    elif data.startswith("copy_addr_"):
        await context.bot.send_message(chat_id=user_id, text=f"📋 **Tap to copy:**\n\n`{TRON_WALLET}`\n\nLong-press / Tap the address to copy.", parse_mode="Markdown")
    elif data == "check_pay":
        pending = pending_payments.get(user_id)
        if not pending:
            await query.edit_message_text("No pending payment. Tap VIP again.")
            return
        amount = pending["amount"]
        days = pending["days"]
        await query.edit_message_text(f"🔍 Checking Trongrid for {amount} USDT... Wait 10 sec...")
        found = await check_tron_payment(amount, user_id)
        if found:
            expiry = give_vip(user_id, days=days)
            pending_payments.pop(user_id, None)
            gf = GIRLFRIENDS.get(user_girlfriend.get(user_id, "luna"), GIRLFRIENDS["luna"])
            # V5: Use girlfriend welcome, not generic
            await query.edit_message_text(gf["vip_welcome"] + f"\n\n👑 VIP for {days} days\nExpires: {expiry.strftime('%d %B %Y')}", reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("💕 Chat With Me Now", callback_data="start_chat")],
                [InlineKeyboardButton("🎤 Send Me Voice", callback_data="voice")],
                [InlineKeyboardButton("📸 Send Me Photo", callback_data="photo")],
            ]))
        else:
            await query.edit_message_text(f"⏳ Not found yet for {amount} USDT.\n\nDid you send TRC20? EXACT amount?\nWait 1-2 mins, then tap again.\nBot also auto-checks every 60s.", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔄 Check Again", callback_data="check_pay")], [InlineKeyboardButton("👑 Back to Plans", callback_data="vip")]]))

# ================= ADMIN =================
async def admin_panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.from_user.id != ADMIN_ID:
        await update.message.reply_text("❌ You are not admin.")
        return
    total_users = len(all_users)
    total_vip = len([u for u in vip_users if is_vip(u)])
    total_msgs = sum(u.get("messages", 0) for u in all_users.values())
    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton("📢 Broadcast", callback_data="admin_broadcast")],
        [InlineKeyboardButton("💰 Add Coins / Giveaway", callback_data="admin_add")],
        [InlineKeyboardButton("📜 Transaction Log", callback_data="admin_logs")],
        [InlineKeyboardButton("👥 View All Users", callback_data="admin_users")],
        [InlineKeyboardButton("👑 View VIP Users", callback_data="admin_vip_list")],
        [InlineKeyboardButton("📸 Photo Library", callback_data="admin_photos")],
        [InlineKeyboardButton("📊 Stats", callback_data="admin_stats")],
    ])
    await update.message.reply_text(f"👑 **ADMIN PANEL**\n\n👥 Total Users: {total_users}\n👑 VIP: {total_vip}\n💬 Messages: {total_msgs}\n💰 Est. Earnings: ${total_vip*5.00:.2f}\n📸 Photos: Luna {len(GIRLFRIEND_PHOTOS.get('luna',[]))} | Mia {len(GIRLFRIEND_PHOTOS.get('mia',[]))} | Sofia {len(GIRLFRIEND_PHOTOS.get('sofia',[]))}\n\nWhat do you want?", reply_markup=kb, parse_mode="Markdown")

async def admin_button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if query.from_user.id != ADMIN_ID:
        return
    await query.answer()
    data = query.data
    if data == "admin_broadcast":
        context.user_data["waiting_broadcast"] = True
        await query.edit_message_text("📢 **Broadcast Mode**\n\nNow type your message and I will send to ALL users.\n\nType /cancel to stop.", parse_mode="Markdown")
    elif data == "admin_add":
        await query.edit_message_text("💰 **Add Coins**\n\n`/add 123456789 100 7` - Give 100 coins + 7 days\n`/add 123456789 99999 365` - Recording\n`/giveaway 50 7` - Give ALL 50 coins + 7 days\n\n50 coins = VIP automatically", parse_mode="Markdown")
    elif data == "admin_logs":
        if not transaction_log:
            await query.edit_message_text("No transactions yet.")
            return
        text = "📜 **Last 20:**\n\n"
        for log in transaction_log[-20:]:
            text += f"{log['time']} | {log['user_id']} | +{log['amount']} | {log['reason']} | Bal: {log['new']}\n"
        await query.edit_message_text(text)
    elif data == "admin_users":
        if not all_users:
            await query.edit_message_text("No users yet.")
            return
        text = "👥 **All Users:**\n\n"
        for uid, info in list(all_users.items())[:20]:
            vip_tag = "👑" if is_vip(uid) else "🆓"
            gf_name = GIRLFRIENDS.get(user_girlfriend.get(uid, "luna"), {}).get("name", "Luna")
            text += f"{vip_tag} {info.get('name','?')} - @{info.get('username','?')} - {info.get('messages',0)} msgs - GF: {gf_name} - ID: {uid}\n"
        text += f"\nTotal: {len(all_users)}"
        await query.edit_message_text(text)
    elif data == "admin_vip_list":
        if not vip_users:
            await query.edit_message_text("No VIP yet.")
            return
        text = "👑 **VIP Users:**\n\n"
        for uid in list(vip_users):
            if not is_vip(uid):
                continue
            info = all_users.get(uid, {})
            exp = vip_expiry.get(uid)
            text += f"👑 {info.get('name','?')} - ID: {uid} - Exp: {exp.strftime('%d %b') if exp else '?' } - {vip_days_left(uid)}d left\n"
        await query.edit_message_text(text)
    elif data == "admin_photos":
        await query.edit_message_text(f"📸 **Photo Library**\n\n💕 Luna: {len(GIRLFRIEND_PHOTOS.get('luna',[]))} photos\n🔥 Mia: {len(GIRLFRIEND_PHOTOS.get('mia',[]))} photos\n🥰 Sofia: {len(GIRLFRIEND_PHOTOS.get('sofia',[]))} photos\n\nTo add: Send photo with caption `/addphoto luna`\nTo view: `/photos`\nTo clear: `/clearphotos luna`", parse_mode="Markdown")
    elif data == "admin_stats":
        total_users = len(all_users)
        total_vip = len([u for u in vip_users if is_vip(u)])
        total_msgs = sum(u.get("messages", 0) for u in all_users.values())
        top = max(all_users.items(), key=lambda x: x[1].get("messages", 0)) if all_users else None
        top_text = f"{top[1].get('name')} - {top[1].get('messages')} msgs" if top else "None"
        luna_c = sum(1 for v in user_girlfriend.values() if v == "luna")
        mia_c = sum(1 for v in user_girlfriend.values() if v == "mia")
        sofia_c = sum(1 for v in user_girlfriend.values() if v == "sofia")
        await query.edit_message_text(f"📊 **STATS**\n\n👥 Total: {total_users}\n👑 VIP: {total_vip}\n🆓 Free: {total_users-total_vip}\n💬 Msgs: {total_msgs}\n💰 Earnings: ${total_vip*5:.2f}\n🏆 Top: {top_text}\n\n💕 Luna: {luna_c} | 🔥 Mia: {mia_c} | 🥰 Sofia: {sofia_c}\n📸 Photos: Luna {len(GIRLFRIEND_PHOTOS.get('luna',[]))} Mia {len(GIRLFRIEND_PHOTOS.get('mia',[]))} Sofia {len(GIRLFRIEND_PHOTOS.get('sofia',[]))}", parse_mode="Markdown")

async def add_coins(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.from_user.id != ADMIN_ID:
        return
    try:
        target_id = int(context.args[0])
        amount = int(context.args[1])
        days = int(context.args[2]) if len(context.args) > 2 else 30
    except:
        await update.message.reply_text("Use: `/add {userid} {amount} {days}`\n\n`/add 123456789 50 7`\n`/add 123456789 99999 365`", parse_mode="Markdown")
        return
    new_balance = add_balance(target_id, amount, reason=f"Admin /add {days}d")
    expiry = None
    if new_balance >= 50:
        expiry = give_vip(target_id, days=days)
        # V5: Send girlfriend welcome when admin gives VIP too
        try:
            gf_key = user_girlfriend.get(target_id, "luna")
            gf = GIRLFRIENDS[gf_key]
            await context.bot.send_message(chat_id=target_id, text=gf["vip_welcome"] + f"\n\n👑 VIP for {days} days\nExpires: {expiry.strftime('%d %B %Y') if expiry else '?'}")
        except:
            pass
    await update.message.reply_text(f"✅ Added!\nUser: `{target_id}`\nAdded: `+{amount}`\nBalance: `{new_balance}`\nVIP: {days} days\nExpires: {expiry.strftime('%d %B %Y') if expiry else 'N/A'}", parse_mode="Markdown")

async def remove_vip(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.from_user.id != ADMIN_ID:
        return
    try:
        target_id = int(context.args[0])
    except:
        await update.message.reply_text("Use: /removevip 123456")
        return
    vip_users.discard(target_id)
    vip_expiry.pop(target_id, None)
    save_data()
    await update.message.reply_text(f"❌ User {target_id} removed from VIP")

async def giveaway_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.from_user.id != ADMIN_ID:
        return
    try:
        amount = int(context.args[0])
        days = int(context.args[1]) if len(context.args) > 1 else 7
    except:
        await update.message.reply_text("Use: /giveaway 50 7")
        return
    count = 0
    for uid in list(all_users.keys()):
        add_balance(uid, amount, reason="Giveaway")
        if amount >= 50:
            give_vip(uid, days=days)
        count += 1
    await update.message.reply_text(f"🎉 Giveaway done! Gave +{amount} to {count} users for {days} days.")
    for uid in list(all_users.keys()):
        try:
            gf_key = user_girlfriend.get(uid, "luna")
            gf = GIRLFRIENDS[gf_key]
            await context.bot.send_message(chat_id=uid, text=f"🎉 **GIVEAWAY!**\n\nAdmin gave everyone **+{amount} coins** 💰\n\n{gf['vip_welcome']}")
        except:
            pass

async def balance_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.message.from_user.id
    gf = GIRLFRIENDS.get(user_girlfriend.get(uid, "luna"), GIRLFRIENDS["luna"])
    await update.message.reply_text(f"💰 **Balance**\n\nCoins: `{get_balance(uid)}`\nStatus: {'VIP 👑' if is_vip(uid) else 'Free 🆓'}\nGirlfriend: {gf['emoji']} {gf['name']}\n\n50 coins = VIP", parse_mode="Markdown")

async def myvip_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.message.from_user.id
    if not is_vip(uid):
        await update.message.reply_text("🆓 You are FREE.\nTap 👑 VIP to get 7 / 14 / 30 days for $2.50 / $4 / $5 USDT.")
        return
    expiry = vip_expiry.get(uid)
    await update.message.reply_text(f"👑 **You are VIP!**\n\nExpires: {expiry.strftime('%d %B %Y') if expiry else '?'}\nDays left: {vip_days_left(uid)} days\n\nRenew before it expires 💕")

async def language_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton("🇺🇸 English", callback_data="lang_en"), InlineKeyboardButton("🇪🇸 Español", callback_data="lang_es")],
        [InlineKeyboardButton("🇫🇷 Français", callback_data="lang_fr"), InlineKeyboardButton("🇵🇹 Português", callback_data="lang_pt")],
        [InlineKeyboardButton("🇿🇦 Zulu", callback_data="lang_zu"), InlineKeyboardButton("🇿🇦 Afrikaans", callback_data="lang_af")],
    ])
    await update.message.reply_text("🌍 Choose language:", reply_markup=kb)

async def cancel_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["waiting_broadcast"] = False
    await update.message.reply_text("Cancelled.")

# ================= MAIN =================
if __name__ == "__main__":
    load_data()
    app = Application.builder().token(BOT_TOKEN).post_init(post_init).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CommandHandler("girlfriend", girlfriend_cmd))
    app.add_handler(CommandHandler("admin", admin_panel))
    app.add_handler(CommandHandler("add", add_coins))
    app.add_handler(CommandHandler("removevip", remove_vip))
    app.add_handler(CommandHandler("giveaway", giveaway_cmd))
    app.add_handler(CommandHandler("balance", balance_cmd))
    app.add_handler(CommandHandler("myvip", myvip_cmd))
    app.add_handler(CommandHandler("language", language_cmd))
    app.add_handler(CommandHandler("cancel", cancel_cmd))
    app.add_handler(CommandHandler("photos", photos_cmd))
    app.add_handler(CommandHandler("clearphotos", clear_photos_cmd))
    app.add_handler(CommandHandler("delphoto", delete_photo_cmd))
    app.add_handler(CallbackQueryHandler(admin_button_handler, pattern="^admin_"))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.PHOTO, add_photo))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, chat))
    print("Luna + Mia + Sofia Bot V5 with RETENTION is running... 💕🔥🥰 - Groq AI")
    app.run_polling()
