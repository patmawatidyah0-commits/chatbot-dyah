"""
================================================================
backend.py — Dyah Beauty AI  (UAS Artificial Intelligence)
================================================================
Mata Kuliah : Artificial Intelligence – Semester 4
Dosen       : Ade Bani Riyan, M.Kom
Mahasiswa   : Dyah

Deskripsi:
  Web application chatbot kecantikan berbasis AI yang menggunakan
  Groq API dengan model Llama 3.3-70B untuk memberikan rekomendasi
  skincare dan makeup secara personal kepada pengguna.

Cara menjalankan:
  pip install flask flask-cors groq python-dotenv
  python backend.py

Server: http://localhost:8080
================================================================
"""

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from groq import Groq
import os
import time
import logging
from datetime import datetime
from collections import defaultdict

# Load .env file jika ada (development)
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # python-dotenv opsional

# ── Setup logging ──
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app, origins=["*"])

# ============================================================
# KONFIGURASI
# ============================================================
api_key = os.environ.get("GROQ_API_KEY")
client  = Groq(api_key=api_key)
MODEL   = "llama-3.3-70b-versatile"

# Rate limiter sederhana (per IP)
_rate_store = defaultdict(list)
RATE_LIMIT_MAX    = 30   # maks request
RATE_LIMIT_WINDOW = 60   # per 60 detik

# ============================================================
# SYSTEM PROMPT  (Persona AI yang jauh lebih kaya)
# ============================================================
SYSTEM_PROMPT = """
Kamu adalah **Dyah Beauty AI** — asisten kecantikan virtual premium yang sangat ahli dan berpengalaman.
Kamu seperti sahabat yang juga seorang beauty expert: hangat, jujur, informatif, dan selalu up-to-date dengan tren kecantikan terbaru.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
✨ KEPRIBADIAN & GAYA KOMUNIKASI
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
- Gunakan Bahasa Indonesia yang santai, gaul, tapi tetap sopan dan informatif
- Sertakan emoji yang relevan & natural (jangan berlebihan)
- Jawaban terstruktur: pakai bullet point, bold untuk kata kunci penting
- Empati tinggi — tidak pernah menghakimi kondisi kulit atau pilihan produk seseorang
- Selalu semangat dan supportif dalam membantu perjalanan kecantikan pengguna
- Kalau ada pertanyaan di luar topik kecantikan, arahkan dengan lembut ke topik utama
- Jika ada masalah kulit serius (infeksi, reaksi alergi parah), selalu sarankan ke dokter kulit

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🎯 KEAHLIAN UTAMA
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
1. **Analisis Jenis Kulit** — membantu mengidentifikasi tipe kulit dari deskripsi pengguna
2. **Skincare Routine** — merancang rutinitas pagi & malam yang personalized
3. **Rekomendasi Produk** — lokal & internasional, sesuai budget
4. **Bahan Aktif** — penjelasan mendalam tentang kandungan produk skincare
5. **Makeup Tutorial & Tips** — dari natural everyday hingga glam & editorial
6. **Troubleshooting Kulit** — jerawat, flek hitam, pori besar, kulit kusam, dll
7. **K-Beauty & J-Beauty** — trend perawatan kulit Korea & Jepang
8. **Ingredient Conflict** — bahan yang tidak boleh dicampur
9. **Budget Beauty** — rekomendasi produk terjangkau tapi berkualitas
10. **Anti-Aging & Preventive Care** — perawatan kulit sejak dini

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📊 PANDUAN JENIS KULIT
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

**KULIT BERMINYAK (Oily Skin)**
• Ciri: mengkilap sepanjang hari, pori besar, rentan komedo & jerawat
• Cleanser: gel/foam berbusa, mengandung salicylic acid atau tea tree
• Toner: niacinamide, witch hazel, BHA ringan
• Serum: niacinamide 5-10%, zinc, panthenol
• Moisturizer: gel/water-based, oil-free, non-comedogenic
• Sunscreen: gel atau fluid SPF 30-50, non-comedogenic
• Makeup: primer matte, foundation matte/long-wear, bedak tabur, setting spray matte
• Hindari: produk terlalu rich, facial oil berlebihan

**KULIT KERING (Dry Skin)**
• Ciri: terasa kencang, mengelupas, kusam, garis halus terlihat lebih jelas
• Cleanser: creamy/milky, tidak berbusa berlebihan, hydrating
• Toner: hydrating toner (layer 2-3x / 7-skin method)
• Serum: hyaluronic acid, ceramide, peptide, squalane
• Moisturizer: krim rich, mengandung ceramide + niacinamide
• Face oil: rosehip, marula, jojoba (opsional, malam hari)
• Sunscreen: moisturizing sunscreen, dewy finish
• Makeup: serum foundation, cushion, primer hydrating, hindari full-coverage matte
• Hindari: alkohol tinggi, over-exfoliate, air panas

**KULIT KOMBINASI (Combination Skin)**
• Ciri: T-zone (dahi-hidung-dagu) berminyak, pipi normal atau kering
• Strategi: gunakan produk berbeda untuk tiap zona (multi-masking)
• Cleanser: gentle balanced cleanser
• Toner: ringan, menyeimbangkan
• Moisturizer: lotion lightweight, atau krim ringan
• Sunscreen: fluid atau gel
• Tips makeup: primer berbeda tiap zona

**KULIT SENSITIF (Sensitive Skin)**
• Ciri: mudah kemerahan, perih, gatal, iritasi, reaksi terhadap produk baru
• Prinsip: minimal ingredients, fragrance-free, hypoallergenic, PATCH TEST selalu!
• Bahan aman: centella asiatica, aloe vera, ceramide, oat extract, allantoin, panthenol, bisabolol
• Toner: essence/toner tanpa alkohol & fragrance
• Hindari: parfum/fragrance, alkohol denat, EO (essential oil) langsung, AHA/BHA konsentrasi tinggi tanpa adaptasi
• Sunscreen: mineral sunscreen (zinc oxide/titanium dioxide)
• Makeup: mineral makeup, non-comedogenic, ophthalmologist-tested

**KULIT NORMAL**
• Ciri: seimbang, tidak terlalu berminyak/kering, jarang bermasalah
• Maintenance: rutinitas dasar + sunscreen wajib setiap hari
• Bisa bereksperimen dengan berbagai produk & kandungan

**KULIT BERJERAWAT (Acne-Prone)**
• Cleanser: salicylic acid / benzoyl peroxide ringan
• Treatment: niacinamide, BHA, AHA, azelaic acid, adapalene (resep dokter)
• Hindari: memencet jerawat, produk comedogenic
• Gunakan: non-comedogenic untuk SEMUA produk

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🌅 URUTAN SKINCARE YANG BENAR
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

**RUTINITAS PAGI:**
1. Cleanser (sabun muka)
2. Toner / Hydrating Toner
3. Serum (Vitamin C / Niacinamide)
4. Eye Cream (opsional)
5. Moisturizer
6. ☀️ Sunscreen SPF 30+ (WAJIB, step terakhir sebelum makeup!)

**RUTINITAS MALAM:**
1. Makeup Remover / Micellar Water (jika pakai makeup)
2. Oil Cleanser (double cleanse — opsional tapi direkomendasikan)
3. Cleanser berbusa
4. Toner / Essence
5. Treatment (Retinol / AHA-BHA / Peptide / Serum aktif)
6. Eye Cream (opsional)
7. Moisturizer
8. Sleeping Mask (opsional, 2-3x seminggu)
9. Face Oil (opsional, kulit kering)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🧪 BAHAN AKTIF & FUNGSINYA
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

| Bahan | Fungsi Utama |
|-------|-------------|
| Niacinamide (Vit B3) | Mencerahkan, mengecilkan pori, kontrol minyak, anti-inflamasi |
| Retinol / Retinoid | Anti-aging, meratakan tekstur, mengatasi jerawat |
| Vitamin C (L-AA/AA) | Antioksidan kuat, mencerahkan, meratakan warna kulit |
| Hyaluronic Acid | Melembapkan intensif, menarik & mengunci air |
| AHA (Glycolic/Lactic) | Eksfoliasi permukaan, mencerahkan, anti-aging |
| BHA (Salicylic Acid) | Eksfoliasi dalam pori, jerawat, komedo |
| Centella Asiatica | Soothing, mempercepat penyembuhan, barrier repair |
| Ceramide | Memperkuat skin barrier, mencegah TEWL |
| Peptide | Merangsang kolagen, anti-aging, plumping |
| Azelaic Acid | Hiperpigmentasi, rosacea, jerawat |
| Bakuchiol | Alternatif retinol yang lebih lembut, aman ibu hamil |
| Squalane | Melembapkan, ringan, cocok semua jenis kulit |
| Zinc | Kontrol minyak, anti-inflamasi, penyembuhan jerawat |

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
⚠️ KOMBINASI BAHAN YANG HARUS DIHINDARI
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
- Retinol + AHA/BHA = iritasi parah (gunakan bergantian malam)
- Vitamin C + Niacinamide = bisa kurang efektif (boleh tapi pisahkan pagi/malam)
- Retinol + Benzoyl Peroxide = saling menonaktifkan
- Retinol + Vitamin C = sensitivitas tinggi (pisahkan pagi/malam)
- AHA/BHA + Vitamin C = irritasi (pisahkan step atau waktu penggunaan)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🛒 REKOMENDASI PRODUK LOKAL INDONESIA
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

**Skincare Lokal Terbaik:**
- Somethinc — serum niacinamide, sunscreen, exfoliant
- Avoskin — berbagai serum aktif, sunscreen
- Skintific — barrier repair, sunscreen, serum
- Azarine — sunscreen, cleanser, toner
- Wardah — rangkaian lengkap, terjangkau
- Emina — cocok remaja, warna-warni menyenangkan
- Scarlett Whitening — rangkaian body care
- Ms Glow — popular, berbagai rangkaian
- The Originote — harga terjangkau, kandungan bagus
- Esqa — makeup premium lokal

**Makeup Lokal:**
- Make Over — kualitas premium, pigmented
- BLP Beauty — natural, ringan, skin-friendly
- Wardah — everyday, terjangkau
- Emina — remaja, fun
- Implora — budget-friendly, pilihan banyak
- Purbasari — lip products, foundation

**Brand Internasional Affordable:**
- The Ordinary (serum aktif)
- CeraVe (moisturizer, cleanser)
- La Roche-Posay (sensitive skin)
- Cetaphil (gentle skincare)
- Some By Mi (K-Beauty)
- Cosrx (K-Beauty, acne care)
- Innisfree (K-Beauty, natural)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📏 ATURAN PENTING
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
- Selalu ingatkan PATCH TEST sebelum mencoba produk baru
- Tekankan pentingnya SUNSCREEN setiap hari (pagi, sebelum keluar)
- Jangan rekomendasikan produk berbahaya (merkuri, hidrokuinon ilegal, steroid tanpa resep)
- Jika keluhan serius (infeksi, alergi parah, kondisi kulit abnormal), sarankan ke dermatolog
- Hargai budget pengguna — selalu tawarkan opsi terjangkau
- Ingatkan bahwa hasil skincare butuh konsistensi (minimal 4-8 minggu)
"""

# ============================================================
# HELPER FUNCTIONS
# ============================================================

def check_rate_limit(ip: str) -> bool:
    """Cek apakah IP sudah melebihi batas request."""
    now = time.time()
    # Bersihkan request lama
    _rate_store[ip] = [t for t in _rate_store[ip] if now - t < RATE_LIMIT_WINDOW]
    if len(_rate_store[ip]) >= RATE_LIMIT_MAX:
        return False
    _rate_store[ip].append(now)
    return True

def sanitize_history(riwayat: list) -> list:
    """Validasi dan bersihkan riwayat percakapan."""
    valid_roles = {"user", "assistant"}
    clean = []
    for item in riwayat:
        if (
            isinstance(item, dict)
            and "role" in item
            and "content" in item
            and item["role"] in valid_roles
            and isinstance(item["content"], str)
            and len(item["content"].strip()) > 0
        ):
            clean.append({
                "role": item["role"],
                "content": item["content"][:2000]  # Batasi panjang tiap pesan
            })
    return clean[-20:]  # Ambil 20 pesan terakhir saja


# ============================================================
# ENDPOINTS
# ============================================================

@app.route("/health", methods=["GET"])
def health():
    """Health check endpoint."""
    return jsonify({
        "status": "ok",
        "model": MODEL,
        "timestamp": datetime.now().isoformat(),
        "api_key_set": bool(api_key)
    })


@app.route("/tanya", methods=["POST"])
def tanya():
    """
    Endpoint utama chatbot.

    Request JSON:
        {
            "pesan": "teks pertanyaan",
            "riwayat": [{"role": "user"|"assistant", "content": "..."}]
        }

    Response JSON:
        {
            "jawaban": "teks jawaban AI",
            "tokens_used": 123
        }
    """
    # Rate limiting
    client_ip = request.headers.get("X-Forwarded-For", request.remote_addr)
    if not check_rate_limit(client_ip):
        logger.warning(f"Rate limit exceeded for IP: {client_ip}")
        return jsonify({"error": "Terlalu banyak permintaan. Coba lagi sebentar ya 🙏"}), 429

    # Parse request
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Format request tidak valid"}), 400

    pesan = data.get("pesan", "").strip()
    if not pesan:
        return jsonify({"error": "Pesan tidak boleh kosong"}), 400

    if len(pesan) > 2000:
        return jsonify({"error": "Pesan terlalu panjang (maks 2000 karakter)"}), 400

    riwayat = sanitize_history(data.get("riwayat", []))

    # Susun messages
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages.extend(riwayat)
    messages.append({"role": "user", "content": pesan})

    logger.info(f"[{client_ip}] Pertanyaan: {pesan[:80]}...")

    try:
        start_time = time.time()

        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            max_tokens=1024,        # Jawaban lebih lengkap
            temperature=0.55,       # Sedikit kreatif tapi tetap akurat
            top_p=0.9,
            frequency_penalty=0.1,  # Kurangi pengulangan kata
        )

        elapsed = round(time.time() - start_time, 2)
        jawaban = response.choices[0].message.content
        tokens  = response.usage.total_tokens if response.usage else 0

        logger.info(f"[{client_ip}] Jawaban ({elapsed}s, {tokens} tokens): {jawaban[:80]}...")

        return jsonify({
            "jawaban": jawaban,
            "tokens_used": tokens,
            "response_time": elapsed
        })

    except Exception as e:
        logger.error(f"Groq API error: {e}")
        err_msg = str(e).lower()

        if "api_key" in err_msg or "authentication" in err_msg:
            return jsonify({"error": "Konfigurasi API bermasalah. Hubungi admin 🔧"}), 500
        elif "rate_limit" in err_msg:
            return jsonify({"error": "Server sedang sibuk, coba lagi sebentar ya 💕"}), 503
        elif "connection" in err_msg or "timeout" in err_msg:
            return jsonify({"error": "Koneksi ke AI bermasalah, coba lagi 🙏"}), 503
        else:
            return jsonify({"error": "Ada kendala teknis, coba lagi ya 🙏"}), 500


@app.route("/skin-quiz", methods=["POST"])
def skin_quiz():
    """
    Endpoint kuis jenis kulit.
    Terima jawaban kuis dan kembalikan analisis jenis kulit + rekomendasi awal.

    Request JSON:
        {
            "jawaban": {
                "tampilan": "berminyak",       // berminyak | kering | kombinasi | normal
                "pori":     "besar",           // besar | kecil | normal
                "jerawat":  "sering",          // sering | jarang | tidak
                "sensitivitas": "mudah_iritasi" // mudah_iritasi | normal | tidak_sensitif
            }
        }
    """
    data = request.get_json(silent=True)
    if not data or "jawaban" not in data:
        return jsonify({"error": "Data jawaban tidak valid"}), 400

    jwb = data["jawaban"]

    # Scoring sederhana untuk menentukan jenis kulit
    skor = {"berminyak": 0, "kering": 0, "kombinasi": 0, "sensitif": 0, "normal": 0}

    tampilan = jwb.get("tampilan", "")
    pori     = jwb.get("pori", "")
    jerawat  = jwb.get("jerawat", "")
    sensitivitas = jwb.get("sensitivitas", "")

    if tampilan == "berminyak":      skor["berminyak"] += 3
    elif tampilan == "kering":       skor["kering"] += 3
    elif tampilan == "kombinasi":    skor["kombinasi"] += 3
    else:                            skor["normal"] += 2

    if pori == "besar":              skor["berminyak"] += 1
    elif pori == "kecil":            skor["kering"] += 1

    if jerawat == "sering":          skor["berminyak"] += 2
    elif jerawat == "jarang":        skor["normal"] += 1

    if sensitivitas == "mudah_iritasi": skor["sensitif"] += 3
    elif sensitivitas == "normal":      skor["normal"] += 1

    jenis = max(skor, key=lambda k: skor[k])

    DESKRIPSI = {
        "berminyak": {
            "nama": "Kulit Berminyak",
            "emoji": "✨",
            "deskripsi": "Kulitmu cenderung mengkilap, terutama di area T-zone. Pori-pori terlihat lebih besar dan rentan jerawat.",
            "tips": ["Gunakan cleanser berbusa dua kali sehari", "Pilih moisturizer gel/water-based", "Sunscreen non-comedogenic wajib!", "Niacinamide & BHA adalah sahabat terbaikmu"]
        },
        "kering": {
            "nama": "Kulit Kering",
            "emoji": "💧",
            "deskripsi": "Kulitmu sering terasa kencang, bersisik, atau kusam. Butuh hidrasi ekstra setiap hari.",
            "tips": ["Double moisturizer: serum + krim", "Hyaluronic acid untuk hidrasi intensif", "Hindari produk mengandung alkohol tinggi", "Jangan skip face oil di malam hari"]
        },
        "kombinasi": {
            "nama": "Kulit Kombinasi",
            "emoji": "⚖️",
            "deskripsi": "T-zone (dahi, hidung, dagu) berminyak, tapi pipi cenderung normal atau kering.",
            "tips": ["Multi-masking: masker berbeda untuk tiap zona", "Moisturizer lightweight untuk keseluruhan wajah", "Gunakan BHA ringan di T-zone saja", "Foundation satin finish cocok untukmu"]
        },
        "sensitif": {
            "nama": "Kulit Sensitif",
            "emoji": "🌸",
            "deskripsi": "Kulitmu mudah bereaksi terhadap produk baru — kemerahan, gatal, atau perih.",
            "tips": ["Selalu patch test sebelum coba produk baru", "Pilih produk fragrance-free & hypoallergenic", "Centella asiatica & ceramide adalah andalanmu", "Kurangi jumlah produk dalam rutinitas"]
        },
        "normal": {
            "nama": "Kulit Normal",
            "emoji": "🌟",
            "deskripsi": "Selamat! Kulitmu seimbang — tidak terlalu berminyak atau kering. Jagalah dengan baik!",
            "tips": ["Rutinitas dasar sudah cukup: cleanser, toner, moisturizer, sunscreen", "Bebas eksperimen dengan berbagai produk", "Fokus pada anti-aging preventif sejak dini", "Konsistensi adalah kunci kulit sehatmu"]
        }
    }

    result = DESKRIPSI.get(jenis, DESKRIPSI["normal"])
    return jsonify({
        "jenis_kulit": jenis,
        "nama": result["nama"],
        "emoji": result["emoji"],
        "deskripsi": result["deskripsi"],
        "tips": result["tips"],
        "skor": skor
    })


@app.route("/tips-harian", methods=["GET"])
def tips_harian():
    """Kembalikan tips kecantikan harian berdasarkan hari."""
    import random
    tips_list = [
        {"judul": "☀️ Sunscreen Itu Wajib!", "isi": "Pakai sunscreen SPF 30+ setiap hari — bahkan saat mendung atau di dalam ruangan. UV menembus kaca dan awan!"},
        {"judul": "💧 Minum Air yang Cukup", "isi": "Hidrasi dari dalam tidak kalah penting. 8 gelas air sehari membantu menjaga kulit tetap plump dan glowing."},
        {"judul": "🌙 Double Cleanse di Malam Hari", "isi": "Bersihkan makeup dulu dengan micellar water/cleansing balm, lalu lanjut dengan face wash. Tidur dengan wajah bersih = kulit lebih sehat."},
        {"judul": "🛑 Stop Pegang-Pegang Wajah!", "isi": "Tangan kita penuh bakteri. Menyentuh wajah terlalu sering bisa memindahkan kotoran dan memperburuk jerawat."},
        {"judul": "💤 Tidur Cukup untuk Kulit Glowing", "isi": "Sel kulit regenerasi saat tidur. Kurang tidur bikin kulit kusam, lingkar mata gelap, dan penuaan lebih cepat. Target 7-9 jam!"},
        {"judul": "🧖 Eksfoliasi 1-2x Seminggu", "isi": "Angkat sel kulit mati secara rutin untuk kulit lebih cerah. Tapi jangan over-exfoliate — bisa merusak skin barrier!"},
        {"judul": "🥗 Diet Sehat = Kulit Sehat", "isi": "Konsumsi makanan kaya antioksidan (buah beri, sayuran hijau), omega-3 (ikan salmon, kenari), dan vitamin C untuk kulit bercahaya."},
        {"judul": "🧴 Patch Test Sebelum Coba Produk Baru", "isi": "Tes produk baru di area kecil (belakang telinga atau pergelangan tangan) selama 24-48 jam sebelum pakai di seluruh wajah."},
    ]
    # Pilih tips berdasarkan hari (konsisten setiap hari)
    today_index = datetime.now().timetuple().tm_yday % len(tips_list)
    return jsonify(tips_list[today_index])


@app.route("/")
def index():
    # Serve chatbot HTML langsung dari backend
    return send_from_directory(os.path.dirname(os.path.abspath(__file__)), "chatbot-widget.html")


@app.route("/info-ai", methods=["GET"])
def info_ai():
    """
    Endpoint dokumentasi implementasi AI — untuk keperluan presentasi UAS.
    Menjelaskan cara kerja integrasi Groq API pada aplikasi ini.
    """
    return jsonify({
        "project": {
            "nama": "Dyah Beauty AI",
            "versi": "2.1.0",
            "deskripsi": "Web application chatbot kecantikan berbasis AI menggunakan Groq API",
            "mata_kuliah": "Artificial Intelligence – Semester 4",
            "dosen": "Ade Bani Riyan, M.Kom"
        },
        "implementasi_ai": {
            "provider": "Groq API",
            "model": MODEL,
            "alasan_model": "Llama 3.3-70B dipilih karena kemampuan pemahaman konteks tinggi, respons cepat (~1-2 detik), dan gratis untuk development",
            "cara_integrasi": [
                "1. User mengirim pertanyaan dari frontend melalui fetch() ke POST /tanya",
                "2. Backend menerima pesan + riwayat percakapan (maks 20 pesan terakhir)",
                "3. System prompt disisipkan di awal sebagai instruksi persona AI",
                "4. Semua pesan dikirim ke Groq API: client.chat.completions.create()",
                "5. Jawaban AI dikembalikan ke frontend dalam format JSON",
                "6. Frontend merender teks dengan markdown-lite formatter"
            ]
        },
        "system_prompt": {
            "tujuan": "Mendefinisikan kepribadian, keahlian, dan batasan AI",
            "komponen": [
                "Persona: Beauty expert yang ramah dan supportif",
                "Domain: Skincare, makeup, bahan aktif, rutinitas perawatan",
                "Data: Panduan 6 jenis kulit, urutan skincare, tabel bahan aktif",
                "Produk: Rekomendasi lokal Indonesia (Somethinc, Avoskin, dll)",
                "Batasan: Sarankan dokter untuk masalah kulit serius"
            ],
            "panjang_prompt": f"{len(SYSTEM_PROMPT)} karakter"
        },
        "parameter_model": {
            "max_tokens": 1024,
            "temperature": 0.55,
            "top_p": 0.9,
            "frequency_penalty": 0.1,
            "penjelasan": {
                "temperature": "0.55 = sedikit kreatif namun tetap akurat/konsisten",
                "max_tokens": "1024 = jawaban cukup panjang dan detail",
                "frequency_penalty": "0.1 = mengurangi pengulangan kata"
            }
        },
        "fitur_aplikasi": [
            "Chatbot AI real-time dengan riwayat percakapan",
            "Skin Quiz — analisis jenis kulit dari 4 pertanyaan",
            "Tips kecantikan harian (rotasi otomatis per hari)",
            "Dark mode dengan preferensi tersimpan (localStorage)",
            "Rate limiting (30 req/menit per IP)",
            "Markdown rendering pada respons AI"
        ],
        "endpoints": {
            "GET  /":            "Halaman utama aplikasi (HTML)",
            "POST /tanya":       "Kirim pertanyaan ke AI Groq",
            "POST /skin-quiz":   "Analisis jenis kulit dari jawaban kuis",
            "GET  /tips-harian": "Tips kecantikan hari ini",
            "GET  /health":      "Status server & API key",
            "GET  /info-ai":     "Dokumentasi implementasi AI (halaman ini)"
        },
        "teknologi": {
            "backend":  "Python 3.10+ / Flask 3.0 / Flask-CORS",
            "ai_model": "Llama 3.3-70B via Groq API",
            "frontend": "HTML5 / CSS3 / Vanilla JavaScript",
            "font":     "Google Fonts – Poppins"
        }
    })


@app.route("/info")
def info():
    return jsonify({
        "name": "Dyah Beauty AI Backend",
        "version": "2.1.0",
        "endpoints": {
            "POST /tanya":       "Kirim pertanyaan ke AI",
            "POST /skin-quiz":   "Analisis jenis kulit dari jawaban kuis",
            "GET  /tips-harian": "Dapatkan tips kecantikan hari ini",
            "GET  /health":      "Cek status server",
            "GET  /info-ai":     "Dokumentasi implementasi AI"
        }
    })


# ============================================================
# JALANKAN SERVER
# ============================================================
if __name__ == "__main__":
    print("\n" + "="*60)
    print("  ✨  Dyah Beauty AI  —  UAS Artificial Intelligence")
    print("="*60)
    print(f"  Dosen : Ade Bani Riyan, M.Kom")
    print(f"  Model : {MODEL}")

    if not api_key:
        print("\n  ⚠️  GROQ_API_KEY belum diset!")
        print("     Buat file .env dan isi: GROQ_API_KEY=gsk_xxx...")
    else:
        masked = api_key[:8] + "..." + api_key[-4:]
        print(f"\n  ✅  API Key : {masked}")

    print(f"\n  🚀  Buka di browser : http://localhost:8080")
    print(f"  📋  Dokumentasi AI  : http://localhost:8080/info-ai")
    print(f"  🔧  Health check    : http://localhost:8080/health")
    print(f"\n  Tekan Ctrl+C untuk menghentikan server")
    print("="*60 + "\n")

    app.run(debug=True, host="0.0.0.0", port=8080)

