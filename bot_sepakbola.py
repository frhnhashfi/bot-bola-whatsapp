import os
import urllib.parse
import feedparser
import requests
from dotenv import load_dotenv
from google import genai
from google.genai import types

# Load file .env saat dijalankan lokal
load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
WA_PHONE = os.getenv("6285155207658")        # Format: 628123456789
WA_API_KEY = os.getenv("WA_API_KEY")    # Dari CallMeBot

client = genai.Client(api_key=GEMINI_API_KEY)

def fetch_football_news():
    """Mengambil 6-8 berita sepak bola terkini dari RSS Feed."""
    # Sumber RSS: Antara News Sepak Bola (Bisa diganti/ditambah)
    feed_url = "https://www.antaranews.com/rss/sepak-bola.xml"
    feed = feedparser.parse(feed_url)
    
    articles = []
    for entry in feed.entries[:8]:
        articles.append(f"Judul: {entry.title}\nRingkasan: {entry.summary}")
    
    return "\n---\n".join(articles)

def ai_football_agent(raw_news):
    """AI Agent untuk memilih 3 berita utama + 1 cerita sejarah sepak bola."""
    prompt = f"""
    Kamu adalah Editor Sepak Bola Profesional dan AI Agent Harian.
    Tugasmu:
    1. Pilih HANYA 3 berita sepak bola paling penting/menarik dari data mentah berikut.
    2. Rangkum setiap berita menjadi 1-2 kalimat poin penting saja (padat, jelas, tidak bertele-tele).
    3. Tambahkan 1 "Fakta/Sejarah Menarik Sepak Bola" (bisa tentang rekor dunia, momen legendaris Piala Dunia/UCL, atau sejarah unik klub ternama).
    4. Format output dalam gaya WhatsApp (*bold* untuk judul, bullet points, emoji yang sesuai).

    Format output WAJIB seperti ini:
    ⚽ *KILAS BOLA PAGI INI* ⚽
    _Update Harian Terkini_

    🔥 *3 Berita Utama:*
    1. *[Klub/Topik]*: [Poin ringkas]
    2. *[Klub/Topik]*: [Poin ringkas]
    3. *[Klub/Topik]*: [Poin ringkas]

    📜 *Sejarah Menarik Hari Ini:*
    [Cerita singkat 2-3 kalimat tentang fakta/momen bersejarah sepak bola dunia]

    ---
    Semoga harimu menyenangkan! 🏆

    Kumpulan Berita Mentah:
    {raw_news}
    """

    response = client.models.generate_content(
        model="gemini-2.5-pro", # Menggunakan Gemini Pro untuk penalaran dan pengetahuan sejarah yang kaya
        contents=prompt,
        config=types.GenerateContentConfig(
            temperature=0.4
        )
    )
    return response.text

def send_whatsapp_message(message_text):
    """Mengirim pesan ringkasan ke WhatsApp pribadi via CallMeBot."""
    encoded_text = urllib.parse.quote(message_text)
    url = f"https://api.callmebot.com/whatsapp.php?phone={WA_PHONE}&text={encoded_text}&apikey={WA_API_KEY}"
    
    response = requests.get(url)
    if response.status_code == 200:
        print("✅ Pesan berhasil dikirim ke WhatsApp!")
    else:
        print(f"❌ Gagal mengirim pesan. Status Code: {response.status_code}, Response: {response.text}")

if __name__ == "__main__":
    print("1. Mengambil berita sepak bola terkini...")
    news_data = fetch_football_news()
    
    print("2. Menjalankan Gemini Pro Agent...")
    summary = ai_football_agent(news_data)
    print("\n--- HASIL RINGKASAN ---")
    print(summary)
    print("-----------------------\n")
    
    print("3. Mengirim ke WhatsApp...")
    send_whatsapp_message(summary)