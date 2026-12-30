import os
from telegram import InlineKeyboardButton as B, InlineKeyboardMarkup as M
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, MessageHandler, filters

TOKEN = os.environ["BOT_TOKEN"]
ADMIN = int(os.environ["ADMIN_ID"])
PRICE = 200
TELEBIRR = "0972537841"
BOOKS = {
    "plan": ("የ2027 Trading Plan መጽሐፍ", "plan.pdf"),
    "psy": ("Trading Psychology - የንግድ ስነ-ልቦና", "psychology.pdf"),
}

async def start(u, c):
    kb = [[B(f"{n} - {PRICE} ብር", callback_data=f"buy:{k}")] for k, (n, _) in BOOKS.items()]
    await u.message.reply_text("እንኳን በደህና መጡ! መጽሐፍ ይምረጡ:", reply_markup=M(kb))

async def buy(u, c):
    q = u.callback_query
    await q.answer()
    k = q.data.split(":")[1]
    c.user_data["book"] = k
    await q.message.reply_text(
        f"{BOOKS[k][0]}\nዋጋ: {PRICE} ብር\nቴሌብር: {TELEBIRR}\n"
        "ከከፈሉ በኋላ የደረሰኙን ፎቶ ወይም የግብይት ቁጥር እዚህ ይላኩ።")

async def receipt(u, c):
    k = c.user_data.get("book")
    if not k:
        await u.message.reply_text("መጀመሪያ /start ብለው መጽሐፍ ይምረጡ።")
        return
    uid = u.effective_user.id
    kb = M([[B("✅ አረጋግጫለሁ", callback_data=f"ok:{uid}:{k}"),
             B("❌ ውድቅ", callback_data=f"no:{uid}:{k}")]])
    await u.message.forward(ADMIN)
    await c.bot.send_message(ADMIN, f"ከ {u.effective_user.full_name} ለ {BOOKS[k][0]}", reply_markup=kb)
    await u.message.reply_text("ተቀብያለሁ። ክፍያው ከተረጋገጠ በኋላ ፋይሉ ይላክልዎታል።")

async def decide(u, c):
    q = u.callback_query
    await q.answer()
    if q.from_user.id != ADMIN:
        return
    a, uid, k = q.data.split(":")
    uid = int(uid)
    if a == "ok":
        with open(BOOKS[k][1], "rb") as f:
            await c.bot.send_document(uid, f)
    else:
        await c.bot.send_message(uid, "ክፍያው አልተረጋገጠም። እባክዎ ትክክለኛ ደረሰኝ ይላኩ።")
    await q.edit_message_text(q.message.text + "\nተጠናቀቀ")

app = ApplicationBuilder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CallbackQueryHandler(buy, pattern="^buy:"))
app.add_handler(CallbackQueryHandler(decide, pattern="^(ok|no):"))
app.add_handler(MessageHandler((filters.PHOTO | filters.TEXT) & ~filters.COMMAND, receipt))
app.run_polling()
