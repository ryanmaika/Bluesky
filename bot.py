import os
from atproto import Client
from google import genai

# 1. Konfigurasi AI (Google GenAI SDK terbaru)
ai_client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

# Ubah prompt ini sesuai topik informasi yang ingin diposting AI Agent
prompt = """
Buatkan 1 postingan singkat dan menarik untuk media sosial Bluesky tentang Crypto
(Berita, Tips, Harga naik dan turun coin, regulasi terupdate crypto, lowongan kerja di crypto, saran buy dan sell coin crypto) 
1 postingan 1 topik misalnya berita terupdate crypro, kemudian postingan selanjutanya mengenai tips cryto (jangan campur da tetapkan 1 topik 
pada 1 postingan)
Maksimal 300 karakter, gunakan bahasa Indonesia yang santai dan 1-2 hashtag relevan.
"""

response = ai_client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents=prompt,
)
isi_postingan = response.text.strip()

# Pastikan tidak melebihi batas 300 karakter Bluesky
if len(isi_postingan) > 290:
    isi_postingan = isi_postingan[:287] + "..."

# 2. Posting ke Bluesky
bsky_client = Client()
bsky_client.login(os.environ["BLUESKY_HANDLE"], os.environ["BLUESKY_APP_PASSWORD"])

post = bsky_client.send_post(text=isi_postingan)
print("Berhasil posting:", isi_postingan)
print("URI:", post.uri)
