import telebot
import requests
from bs4 import BeautifulSoup
import time
import threading
import os
from flask import Flask
TOKEN = os.environ.get("BOT_TOKEN")
bot = telebot.TeleBot(TOKEN)
MOI_ADRESA = ["аэропорт", "аеропорт", "релакс", "relax", "аэрапорт", "фрудгохи"]
videli = set()
MOY_CHAT_ID = None
def proverit():
  novie = []
  urls = [
"https://somon.tj/search/?q=аэропорт",
"https://somon.tj/search/?q=релакс",
"https://m.somon.tj/nedvizhimost/kvartiry/prodazha/",
]
headers = {'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X)'}
for url in urls:
  try:
r = requests.get(url, headers=headers, timeout=20)
soup = BeautifulSoup(r.text, 'html.parser')
kartochki = soup.find_all(['div', 'article', 'li'])
for card in kartochki:
text = card.get_text(" ", strip=True)
if len(text) < 20 or len(text) > 800:
continue
low = text.lower()
est_adres = any(adres in low for adres in MOI_ADRESA)
if not est_adres:
continue
a = card.find('a', href=True)
if not a:
continue
ssilka = a['href']
if ssilka in videli:
continue
videli.add(ssilka)
if not ssilka.startswith('http'):
ssilka = "https://somon.tj" + ssilka
novie.append(text[:300] + "\n" + ssilka)
if len(novie) > 15:
break
except Exception as e:
print("Oshibka:", e)
return novie
@bot.message_handler(commands=['start'])
def start(message):
global MOY_CHAT_ID
MOY_CHAT_ID = message.chat.id
bot.send_message(message.chat.id, "Bot na Render rabotaet 24/7! Slezhu za Aeroport i Relax")
check_now(message)
@bot.message_handler(commands=['check'])
def check_now(message):
bot.send_message(message.chat.id, "Ishu kvartiry...")
novie = proverit()
if novie:
bot.send_message(message.chat.id, f"Nashel {len(novie)} kvartir:")
for kv in novie[:10]:
bot.send_message(message.chat.id, kv)
else:
bot.send_message(message.chat.id, "Poka novyh net.")
def avtomat():
while True:
time.sleep(600)
if MOY_CHAT_ID:
novie = proverit()
for kv in novie:
bot.send_message(MOY_CHAT_ID, "NOVAYA KVARTIRA!\n" + kv)
threading.Thread(target=avtomat, daemon=True).start()
Flask - чтобы Render не выключил бота
app = Flask(name)
@app.route('/')
def home():
return "Bot rabotaet!"
if name == "main":
threading.Thread(target=lambda: bot.polling(none_stop=True), daemon=True).start()
port = int(os.environ.get("PORT", 10000))
app.run(host="0.0.0.0", port=port)
