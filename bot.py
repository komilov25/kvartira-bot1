import telebot
import requests
from bs4 import BeautifulSoup
import threading
import os
from flask import Flask
TOKEN = os.environ.get("BOT_TOKEN")
bot = telebot.TeleBot(TOKEN)
#Что бы ты ни написал - будем искать это
def iskat_kvartiry(zapros):
novie = []
# Сомон понимает запрос прямо в ссылке
urls = [
f"https://somon.tj/search/?q={zapros}",
f"https://m.somon.tj/search/?q={zapros}",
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
# Проверяем, что в карточке есть твой адрес
if zapros.lower() not in low:
continue
a = card.find('a', href=True)
if not a:
continue
ssilka = a['href']
if not ssilka.startswith('http'):
ssilka = "https://somon.tj" + ssilka
# Чтобы не было дублей
if ssilka in [x.split("\n")[-1] for x in novie]:
continue
novie.append(text[:300] + "\n" + ssilka)
if len(novie) >= 10:
break
if novie:
break
except Exception as e:
print("Oshibka:", e)
return novie
@bot.message_handler(commands=['start'])
def start(message):
bot.send_message(message.chat.id, "Привет! 👋\nЯ бот для поиска квартир.\n\nНапиши мне адрес, например:\nАэропорт\nРелакс\nСадовая\nФирдавси\n\nИ я найду квартиры там!")
@bot.message_handler(content_types=['text'])
def poisk(message):
adres = message.text.strip()
if adres.startswith('/'):
return
bot.send_message(message.chat.id, f"Ищу квартиры: {adres}... ⏳")
kvartiry = iskat_kvartiry(adres)
if kvartiry:
bot.send_message(message.chat.id, f"Нашёл {len(kvartiry)} квартир по адресу {adres}:")
for kv in kvartiry:
bot.send_message(message.chat.id, kv)
else:
bot.send_message(message.chat.id, f"По адресу '{adres}' пока ничего нет 😔\nПопробуй написать по-другому, например: Аэропорт")
bot.send_message(message.chat.id, "Напиши другой адрес, чтобы поискать ещё 👇")
Flask для Render
app = Flask(name)
@app.route('/')
def home():
return "Bot rabotaet!"
if name == "main":
threading.Thread(target=lambda: bot.polling(none_stop=True), daemon=True).start()
port = int(os.environ.get("PORT", 10000))
app.run(host="0.0.0.0", port=port)
