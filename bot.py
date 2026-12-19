import os
from atproto import Client
import google.generativeai as genai

# 1. Konfigurasi AI (Gemini API Gratis)
genai.configure(api_key=os.environ["GEMINI_API_KEY"])
model = genai.GenerativeModel("gemini-2.5-flash")

# Ubah prompt ini sesuai topik informasi yang ingin diposting AI Agent
prompt = """
Buatkan 1 postingan singkat dan menarik untuk media sosial Bluesky tentang 
Ekonomi di Indonesia hari ini. 
Maksimal 250 karakter, gunakan bahasa Indonesia yang santai dan 1-2 hashtag relevan.
"""

response = model.generate_content(prompt)
isi_postingan = response.text.strip()

# Pastikan tidak melebihi batas 300 karakter Bluesky
if len(isi_postingan) > 290:
    isi_postingan = isi_postingan[:287] + "..."

# 2. Posting ke Bluesky
client = Client()
client.login(os.environ["BLUESKY_HANDLE"], os.environ["BLUESKY_APP_PASSWORD"])

post = client.send_post(text=isi_postingan)
print("Berhasil posting:", isi_postingan)
print("URI:", post.uri)
