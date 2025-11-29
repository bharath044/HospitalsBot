# ============================================================
#  HOSPITAL TELEGRAM BOT (Old Code Kept Exactly Same)
#  ONLY 2 SMALL ADDITIONS DONE:
#  (1) Greeting Card
#  (2) Auto Keyword Detection
# ============================================================

import os
import json
from datetime import datetime
from groq import Groq

from telegram import Update, ReplyKeyboardMarkup, ReplyKeyboardRemove
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ConversationHandler,
    ContextTypes,
    filters
)

# ============================================================
# ENVIRONMENT
# ============================================================
TOKEN = os.environ.get("TELEGRAM_TOKEN", "8585714924:AAEFAjrSIroJ9c_GihFwn5TKe-oNrknEV88")
GROQ_KEY = os.environ.get("GROQ_API_KEY", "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")
groq_client = Groq(api_key=GROQ_KEY)

# ============================================================
# HOSPITAL DATA (OLD – NOT CHANGED)
# ============================================================
DATA = {
    "hospital_name": "Jai Sai Hospital",
    "location": "Coimbatore, Tamil Nadu",
    "reception": "0422-4242424",
    "ambulance": "+91 90039 99999",
    "email": "info@jaisaihospital.in",

    "bed_capacity": {
        "General Ward": 35,
        "Semi-Private Rooms": 25,
        "Private Rooms": 20,
        "Deluxe Rooms": 10,
        "ICU Beds": 10
    },

    "room_tariff": {
        "General Ward": 1500,
        "Semi-Private": 2800,
        "Private Room": 4200,
        "Deluxe Room": 6000,
        "ICU": 8500
    },

    "lab_pricing": {
        "basic": {
            "CBC": 300,
            "ESR": 150,
            "CRP": 450,
            "FBS": 140
        },
        "imaging": {
            "X-Ray": 450,
            "Ultrasound": "1200–2500",
            "CT Scan": "4000–8000",
            "MRI": "7000–16000"
        }
    },

    "insurance": [
        "Star Health", "Reliance", "HDFC Ergo",
        "ICICI Lombard", "Bajaj Allianz",
        "Ayushman Bharat", "CMCHIS"
    ],

    "departments": [
        "General Medicine", "Orthopaedics",
        "Obstetrics & Gynaecology", "Paediatrics", "Cardiology"
    ],

    "doctors": {
        "General Medicine": [
            {"name": "Dr. Ramesh Kumar", "time": "9 AM – 1 PM"},
            {"name": "Dr. A. Priya", "time": "4 PM – 7 PM"}
        ],
        "Orthopaedics": [
            {"name": "Dr. S. Karthik", "time": "10 AM – 1 PM"},
            {"name": "Dr. Manoj Dev", "time": "5 PM – 8 PM"}
        ],
        "Obstetrics & Gynaecology": [
            {"name": "Dr. Revathi S", "time": "10 AM – 2 PM"},
            {"name": "Dr. Shalini M", "time": "4 PM – 7 PM"}
        ],
        "Paediatrics": [
            {"name": "Dr. A. Mohammed", "time": "9 AM – 1 PM"},
            {"name": "Dr. Divya V", "time": "5 PM – 8 PM"}
        ],
        "Cardiology": [
            {"name": "Dr. Gopinath R", "time": "10 AM – 12 PM"},
            {"name": "Dr. Shree Harini", "time": "4 PM – 6 PM"}
        ]
    },

    "faq": {
        "op_timings": "Monday – Saturday: 9 AM – 7 PM",
        "appointment": [
            "• Use /book command",
            "• Or call Reception: 0422-4242424"
        ]
    }
}


# ============================================================
# APPOINTMENT FILE (OLD CODE)
# ============================================================
APPT_FILE = "appointments.json"
if not os.path.exists(APPT_FILE):
    json.dump([], open(APPT_FILE, "w"))

SELECT_DEPT, SELECT_DOC, SELECT_DATE, CONFIRM = range(4)


# ============================================================
# GROQ LLM (OLD CODE)
# ============================================================
async def ask_groq(question: str):
    try:
        chat = groq_client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "system", "content": "You are a helpful hospital assistant."},
                {"role": "user", "content": question}
            ]
        )
        return chat.choices[0].message.content
    except Exception as e:
        return f"Error: {e}"


# ============================================================
# NEW: STARTING GREETING CARD (ONLY ADD)
# ============================================================
async def welcome_card():
    return (
        f"🏥 *{DATA['hospital_name']}*\n"
        f"📍 {DATA['location']}\n\n"
        f"☎ Reception: {DATA['reception']}\n"
        f"🚑 Ambulance: {DATA['ambulance']}\n"
        f"📧 Email: {DATA['email']}"
    )


# ============================================================
# COMMAND HANDLERS (NOT MODIFIED)
# ============================================================
async def start(update, context):
    msg = await welcome_card()
    await update.message.reply_markdown(msg)

async def help(update, context):
    await update.message.reply_text("/info\n/departments\n/doctors <dept>\n/beds\n/rooms\n/labs\n/insurance\n/faq\n/book\n/ask <q>")

async def info(update, context):
    msg = await welcome_card()
    await update.message.reply_markdown(msg)

async def departments(update, context):
    await update.message.reply_text("\n".join(DATA["departments"]))

async def doctors(update, context):
    args = context.args
    if not args:
        await update.message.reply_text("Usage: /doctors Cardiology")
        return

    dept = " ".join(args)
    if dept not in DATA["doctors"]:
        await update.message.reply_text("Invalid department")
        return

    text = f"Doctors in {dept}:\n\n"
    for d in DATA["doctors"][dept]:
        text += f"• {d['name']} ({d['time']})\n"

    await update.message.reply_text(text)

async def beds(update, context):
    text = "\n".join([f"{k}: {v}" for k, v in DATA["bed_capacity"].items()])
    await update.message.reply_text(text)

async def rooms(update, context):
    text = "\n".join([f"{k}: ₹{v}" for k, v in DATA["room_tariff"].items()])
    await update.message.reply_text(text)

async def labs(update, context):
    l = DATA["lab_pricing"]
    text = "Basic Tests:\n"
    for k,v in l["basic"].items(): text += f"• {k}: ₹{v}\n"
    text += "\nImaging:\n"
    for k,v in l["imaging"].items(): text += f"• {k}: {v}\n"
    await update.message.reply_text(text)

async def insurance(update, context):
    await update.message.reply_text("\n".join(DATA["insurance"]))

async def faq(update, context):
    f = DATA["faq"]
    msg = f"OP Timings: {f['op_timings']}\n" + "\n".join(f["appointment"])
    await update.message.reply_text(msg)


# ============================================================
# BOOKING (OLD CODE - NOT CHANGED)
# ============================================================
async def book(update, context):
    kb = [[d] for d in DATA["departments"]]
    await update.message.reply_text("Select department:", reply_markup=ReplyKeyboardMarkup(kb, one_time_keyboard=True))
    return SELECT_DEPT

async def sel_dept(update, context):
    dept = update.message.text
    context.user_data["dept"] = dept

    kb = [[d["name"]] for d in DATA["doctors"][dept]]
    await update.message.reply_text("Select doctor:", reply_markup=ReplyKeyboardMarkup(kb, one_time_keyboard=True))
    return SELECT_DOC

async def sel_doc(update, context):
    context.user_data["doctor"] = update.message.text
    await update.message.reply_text("Enter date (YYYY-MM-DD):", reply_markup=ReplyKeyboardRemove())
    return SELECT_DATE

async def sel_date(update, context):
    date = update.message.text
    try: datetime.strptime(date, "%Y-%m-%d")
    except:
        await update.message.reply_text("Invalid date format")
        return SELECT_DATE

    context.user_data["date"] = date

    summary = (
        f"Confirm Appointment:\n\n"
        f"Department: {context.user_data['dept']}\n"
        f"Doctor: {context.user_data['doctor']}\n"
        f"Date: {date}\n\nType YES to confirm"
    )
    await update.message.reply_text(summary)
    return CONFIRM

async def confirm(update, context):
    if update.message.text.lower() != "yes":
        await update.message.reply_text("Cancelled.")
        return ConversationHandler.END

    appts = json.load(open(APPT_FILE))
    appts.append(context.user_data)
    json.dump(appts, open(APPT_FILE, "w"), indent=2)

    await update.message.reply_text("Appointment Confirmed!")
    return ConversationHandler.END


# ============================================================
# ASK COMMAND (OLD CODE)
# ============================================================
async def ask(update, context):
    if not context.args:
        await update.message.reply_text("Usage: /ask chest pain meaning")
        return
    q = " ".join(context.args)
    await update.message.reply_text("🤖 Asking my assistant…")
    ans = await ask_groq(q)
    await update.message.reply_text(f"Answer:\n{ans}")


# ============================================================
# AUTO KEYWORD DETECTION (ONLY NEW ADD)
# ============================================================
async def fallback_llm(update, context):
    text = update.message.text.lower()

    # ⭐ GREETING CARD
    if text in ["hi","hello","hai","hey","start"]:
        msg = await welcome_card()
        await update.message.reply_markdown(msg)
        return

    # ⭐ HOSPITAL BASIC INFO
    if "hospital" in text or "info" in text:
        msg = await welcome_card()
        await update.message.reply_markdown(msg)
        return

    # ⭐ DOCTOR KEYWORD
    if "doctor" in text:
        result = ""
        for dept, docs in DATA["doctors"].items():
            result += f"\n🩺 *{dept}*\n"
            for d in docs:
                result += f"• {d['name']} ({d['time']})\n"
        await update.message.reply_markdown(result)
        return

    # ⭐ ROOM
    if "room" in text:
        msg = "🏨 *Room Tariff*\n"
        for k,v in DATA["room_tariff"].items(): msg += f"• {k}: ₹{v}\n"
        await update.message.reply_markdown(msg)
        return

    # ⭐ BED / ICU
    if "bed" in text or "icu" in text:
        msg = "🛏 *Bed Capacity*\n"
        for k,v in DATA["bed_capacity"].items(): msg += f"• {k}: {v}\n"
        await update.message.reply_markdown(msg)
        return

    # ⭐ LAB
    if "lab" in text or "mri" in text or "ct" in text:
        l = DATA["lab_pricing"]
        msg = "🧪 *Lab Pricing*\n\n*Basic:*\n"
        for k,v in l["basic"].items(): msg += f"• {k}: ₹{v}\n"
        msg += "\n*Imaging:*\n"
        for k,v in l["imaging"].items(): msg += f"• {k}: {v}\n"
        await update.message.reply_markdown(msg)
        return

    # ⭐ INSURANCE
    if "insurance" in text:
        await update.message.reply_markdown("🏦 *Insurance Partners:*\n" + "\n".join(DATA["insurance"]))
        return

    # ⭐ FAQ / APPOINTMENT
    if "appointment" in text or "op" in text:
        f = DATA["faq"]
        msg = f"⏱ *OP Timings:* {f['op_timings']}\n\n"
        msg += "📞 How to Book:\n" + "\n".join(f["appointment"])
        await update.message.reply_markdown(msg)
        return

    # ⭐ NOT MATCHED → LLM
    await update.message.reply_text("🤖 Asking my assistant for help…")
    ans = await ask_groq(text)
    await update.message.reply_text(f"Answer:\n{ans}")


# ============================================================
# MAIN (OLD CODE)
# ============================================================
def main():
    app = ApplicationBuilder().token(TOKEN).build()

    conv = ConversationHandler(
        entry_points=[CommandHandler("book", book)],
        states={
            SELECT_DEPT: [MessageHandler(filters.TEXT & ~filters.COMMAND, sel_dept)],
            SELECT_DOC: [MessageHandler(filters.TEXT & ~filters.COMMAND, sel_doc)],
            SELECT_DATE: [MessageHandler(filters.TEXT & ~filters.COMMAND, sel_date)],
            CONFIRM: [MessageHandler(filters.TEXT & ~filters.COMMAND, confirm)],
        },
        fallbacks=[]
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help))
    app.add_handler(CommandHandler("info", info))
    app.add_handler(CommandHandler("departments", departments))
    app.add_handler(CommandHandler("doctors", doctors))
    app.add_handler(CommandHandler("beds", beds))
    app.add_handler(CommandHandler("rooms", rooms))
    app.add_handler(CommandHandler("labs", labs))
    app.add_handler(CommandHandler("insurance", insurance))
    app.add_handler(CommandHandler("faq", faq))
    app.add_handler(CommandHandler("ask", ask))

    app.add_handler(conv)

    # ⭐ ANY USER TEXT
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, fallback_llm))

    print("BOT RUNNING…")
    app.run_polling()


if __name__ == "__main__":
    main()
