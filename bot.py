import os
import random
import requests
from google import genai

# 1. Konfigurasi AI (tetap sama seperti bot Bluesky)
ai_client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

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
    "Berita besar dunia seperti suku bunga The Fed,tarif perdagangan, kebijakan pajak, atau izin bursa di berbagai negara terhadap pasar crypto",
    "Teknologi atau ekosistem (misalnya Ethereum Layer-2, inovasi di jaringan Bitcoin, atau cross-chain) tanpa harus memaksa orang membeli koin tertentu",
    
]

topik_terpilih = random.choice(topik_list)

prompt = f"""
Kamu adalah seorang analis dan kurator konten crypto untuk media sosial Threads.
Buatlah 1 postingan singkat dan menarik berdasarkan SATU topik berikut:
Topik: {topik_terpilih}

Aturan:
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
isi_postingan = response.text.strip()[:490]

# 2. Posting ke Threads API (2 tahap: Create Container -> Publish)
user_id = os.environ["THREADS_USER_ID"]
access_token = os.environ["THREADS_ACCESS_TOKEN"]

# Tahap A: Buat draf (container) postingan
create_url = f"https://graph.threads.net/v1.0/{user_id}/threads"
create_res = requests.post(
    create_url,
    params={
        "media_type": "TEXT",
        "text": isi_postingan,
        "access_token": access_token,
    },
)
create_data = create_res.json()
creation_id = create_data.get("id")

if not creation_id:
    raise Exception(f"Gagal membuat draf Threads: {create_data}")

# Tahap B: Terbitkan draf tersebut
publish_url = f"https://graph.threads.net/v1.0/{user_id}/threads_publish"
publish_res = requests.post(
    publish_url,
    params={
        "creation_id": creation_id,
        "access_token": access_token,
    },
)
print("Berhasil posting ke Threads:", publish_res.json())
