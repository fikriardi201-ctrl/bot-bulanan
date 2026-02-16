import logging
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, MessageHandler, filters
from datetime import datetime
import re
import requests

logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

APPS_SCRIPT_URL = "https://script.google.com/macros/s/AKfycbyK8yBZO5y1ilcm1KMlqB9XohfJ0LfexXzV7IYvBbvsgFfOaTY5oK2F7b5vCFE7MZ1syw/exec" 

def parse_message(message):
    parts = message.strip().split()
    if len(parts) < 2:
        return None, None
    objek = " ".join(parts[:-1])
    nominal_str = parts[-1].lower()
    match = re.match(r'(\d+)(k?)', nominal_str)
    if not match:
        return None, None
    nominal = int(match.group(1)) * (1000 if match.group(2) == 'k' else 1)
    return objek, nominal

def format_nominal(nominal):
    return f"Rp. {nominal:,}".replace(",", ".")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_message = update.message.text
    objek, nominal = parse_message(user_message)
    if objek is None or nominal is None:
        await update.message.reply_text("Format pesan salah. Contoh: 'Bakso 10k'")
        return
    now = datetime.now()
    hari = now.strftime("%A")
    tanggal = now.strftime("%Y-%m-%d")
    bulan = now.strftime("%B")
    tahun = now.year
    hari_id = {"Monday": "Senin", "Tuesday": "Selasa", "Wednesday": "Rabu", "Thursday": "Kamis", "Friday": "Jumat", "Saturday": "Sabtu", "Sunday": "Minggu"}.get(hari, hari)
    bulan_id = {"January": "Januari", "February": "Februari", "March": "Maret", "April": "April", "May": "Mei", "June": "Juni", "July": "Juli", "August": "Agustus", "September": "September", "October": "Oktober", "November": "November", "December": "Desember"}.get(bulan, bulan)
    response = f"✅ Tercatat\n{hari_id}, {now.day} {bulan_id} {tahun}\nObjek: {objek}\nNominal: {format_nominal(nominal)}"
    await update.message.reply_text(response)
    payload = {"tanggal": tanggal, "hari": hari_id, "bulan": bulan_id, "objek": objek, "nominal": nominal}
    try:
        response = requests.post(APPS_SCRIPT_URL, json=payload)
        if response.status_code != 200:
            logging.error(f"Error: {response.text}")
            await update.message.reply_text("Gagal simpan.")
    except Exception as e:
        logging.error(f"Error: {e}")
        await update.message.reply_text("Gagal simpan.")

if __name__ == '__main__':
    application = ApplicationBuilder().token("8334577436:AAFK8uf8R9T02z6Mb3MQ3ogGthpnk7nIkLY").build()
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    application.run_polling()