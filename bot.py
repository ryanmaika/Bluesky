import io
import os
import random
import urllib.parse
import requests
from PIL import Image
from atproto import Client, models
from google import genai

# 1. Konfigurasi AI (Google GenAI SDK terbaru)
ai_client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

# 2. Daftar pilihan topik crypto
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
print("Topik terpilih:", topik_terpilih)

# 3. Minta Gemini membuat TEKS POSTINGAN + PROMPT GAMBAR sekaligus
prompt = f"""
Kamu adalah seorang analis dan kurator konten crypto untuk media sosial Bluesky.
Berdasarkan SATU topik ini: "{topik_terpilih}"

Buatlah output dengan format PERSIS seperti berikut (tanpa tambahan teks lain):
TEKS: [1 postingan singkat bahasa Indonesia santai & tajam, maks 300 karakter, sertakan 1-2 hashtag. Jika bahas buy/sell wajib tambah DYOR / NFA. Jangan mengarang angka harga pasti.]
IMAGE_PROMPT: [1 deskripsi visual singkat dalam bahasa Inggris untuk AI image generator, gaya modern crypto editorial illustration/3D render, tanpa teks di dalam gambar]
"""

response = ai_client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents=prompt,
)
hasil = response.text.strip()

# Pisahkan TEKS dan IMAGE_PROMPT
isi_postingan = ""
image_prompt = "futuristic cryptocurrency digital finance concept, glowing neon blue and gold, 3d editorial illustration, clean minimal"

for baris in hasil.splitlines():
    if baris.startswith("TEKS:"):
        isi_postingan = baris.replace("TEKS:", "").strip()
    elif baris.startswith("IMAGE_PROMPT:"):
        image_prompt = baris.replace("IMAGE_PROMPT:", "").strip()

if not isi_postingan:
    isi_postingan = hasil[:287]
if len(isi_postingan) > 290:
    isi_postingan = isi_postingan[:287] + "..."

print("Teks postingan:", isi_postingan)
print("Prompt gambar:", image_prompt)

# 4. Generate & unduh gambar GRATIS via Pollinations AI
encoded_prompt = urllib.parse.quote(image_prompt)
image_url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=1024&height=576&nologo=true"

img_data = None
try:
    img_res = requests.get(image_url, timeout=60)
    if img_res.status_code == 200:
        # Kompres ke JPEG agar ukuran pasti di bawah batas 1 MB Bluesky
        img = Image.open(io.BytesIO(img_res.content)).convert("RGB")
        buffer = io.BytesIO()
        img.save(buffer, format="JPEG", quality=85, optimize=True)
        img_data = buffer.getvalue()
        print(f"Gambar berhasil digenerate ({len(img_data) // 1024} KB)")
except Exception as e:
    print("Gagal generate gambar, lanjut posting teks saja:", e)

# 5. Posting ke Bluesky (Teks + Gambar jika berhasil)
bsky_client = Client()
bsky_client.login(os.environ["BLUESKY_HANDLE"], os.environ["BLUESKY_APP_PASSWORD"])

if img_data:
    aspect_ratio = models.AppBskyEmbedDefs.AspectRatio(width=16, height=9)
    post = bsky_client.send_image(
        text=isi_postingan,
        image=img_data,
        image_alt=image_prompt[:200],
        image_aspect_ratio=aspect_ratio,
    )
    print("Berhasil posting teks + gambar! URI:", post.uri)
else:
    post = bsky_client.send_post(text=isi_postingan)
    print("Berhasil posting teks saja! URI:", post.uri)
