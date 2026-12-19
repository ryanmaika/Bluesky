import os
import random
from atproto import Client
from google import genai

# 1. Konfigurasi AI (Google GenAI SDK terbaru)
ai_client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

# 2. Daftar pilihan topik crypto yang akan diacak setiap kali bot berjalan
topik_list = [
    "Hot news crypto dari seluruh dunia yang paling berdampak ke pasar",
    "Regulasi baru di dunia crypto (kebijakan pemerintah, ETF, pajak, atau izin bursa)",
    "Analisis singkat peluang buy atau sell coin populer (wajib sertakan disclaimer DYOR / bukan saran finansial)",
    "Lowongan kerja atau peluang karier di industri Web3 & blockchain (posisi, skill yang dicari, dan alamat pengiriman lamaran)",
    "Arah uang pemain besar (whale atau institusi)",
    "Tren masa depan yang masih terasa asing tapi berpotensi besar",
    "Mengoreksi mitos umum atau kebiasaan yang diam-diam merugikan banyak trader",
    "Contrarian Take (Opini Berlawanan)",
    "Cerita tentang peretasan, rug pull, atau modus phishing Web3",
    "Dampak berita besar dunia seperti suku bunga the Fed, tarif perdagangan, kebijakan pajak, 
    atau izin bursa di berbagai negara terhadap pasar crypto",
    "Perbandingan teknologi atau ekosistem (misalnya Ethereum Layer-2, inovasi di jaringan Bitcoin, atau cross-chain) 
    tanpa harus memaksa orang membeli koin tertentu",
    
]

topik_terpilih = random.choice(topik_list)
print("Topik terpilih:", topik_terpilih)

# 3. Prompt untuk AI Agent
prompt = f"""
Kamu adalah seorang analis dan kurator konten crypto untuk media sosial Bluesky.
Buatlah 1 postingan singkat dan menarik berdasarkan SATU topik berikut:
Topik: {topik_terpilih}

Aturan wajib:
1. Hanya bahas 1 topik di atas secara fokus dan informatif.
2. Gunakan bahasa Indonesia yang santai, tajam, dan mudah dipahami.
3. Jangan mengarang angka harga pasti atau tanggal jika tidak yakin—fokus pada insight, tren, atau konsep utama.
4. Jika topik membahas buy/sell, wajib tambahkan catatan singkat "DYOR / NFA".
5. Maksimal 300 karakter (sudah termasuk hashtag).
6. Sertakan 1-2 hashtag relevan (contoh: #Crypto #Web3 #Bitcoin).
7. Langsung berikan teks postingannya saja, tanpa kalimat pembuka/penutup atau tanda kutip.
8. Untuk memperbagus berikan 1 atau 2 emoji yang sesuai dengan topik pada awal postingan dan akhir postingan.
"""

response = ai_client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents=prompt,
)
isi_postingan = response.text.strip()

# Pastikan tidak melebihi batas 300 karakter Bluesky
if len(isi_postingan) > 290:
    isi_postingan = isi_postingan[:287] + "..."

# 4. Posting ke Bluesky
bsky_client = Client()
bsky_client.login(os.environ["BLUESKY_HANDLE"], os.environ["BLUESKY_APP_PASSWORD"])

post = bsky_client.send_post(text=isi_postingan)
print("Berhasil posting:", isi_postingan)
print("URI:", post.uri)
