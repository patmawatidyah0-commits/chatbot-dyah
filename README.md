# ✨ Dyah Beauty AI — Chatbot Kecantikan Berbasis AI

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10+-blue?logo=python" />
  <img src="https://img.shields.io/badge/Flask-3.0-green?logo=flask" />
  <img src="https://img.shields.io/badge/Groq-Llama%203.3-orange" />
  <img src="https://img.shields.io/badge/License-MIT-pink" />
</p>

> Asisten kecantikan virtual bertenaga AI yang membantu pengguna menemukan skincare routine dan rekomendasi makeup yang tepat sesuai jenis kulit — **gratis dan 24/7**.

---

## 🌸 Fitur Unggulan

| Fitur | Deskripsi |
|-------|-----------|
| 🤖 **AI Cerdas** | Powered by Llama 3.3-70B via Groq API — respons cepat & akurat |
| 💬 **Chat Natural** | Percakapan dalam Bahasa Indonesia yang santai & informatif |
| 🧴 **Skincare Expert** | Rekomendasi berdasarkan 6 jenis kulit (berminyak, kering, kombinasi, sensitif, normal, acne-prone) |
| 💄 **Makeup Guide** | Tips dari natural everyday hingga glam & K-beauty |
| 🔬 **Ingredient Checker** | Penjelasan bahan aktif & kombinasi yang tidak boleh dicampur |
| 💰 **Budget Beauty** | Rekomendasi produk lokal Indonesia yang terjangkau |
| 🌙 **Dark Mode** | Toggle dark/light mode dengan preferensi tersimpan |
| 📱 **Responsive** | Optimal di desktop, tablet, dan mobile |
| 📊 **Skin Quiz** | Kuis interaktif untuk menentukan jenis kulit |
| ⏱️ **Rate Limiting** | Perlindungan dari abuse (30 req/menit per IP) |
| 📝 **History** | Riwayat percakapan tersimpan dalam sesi |

---

## 🗂️ Struktur Project

```
chatbot-Dyah/
├── backend.py          # Flask API server
├── chatbot-widget.html # Frontend (single-page app)
├── requirements.txt    # Python dependencies
├── .env.example        # Template environment variables
├── .gitignore          # Git ignore rules
└── README.md           # Dokumentasi ini
```

---

## 🚀 Cara Menjalankan

### 1. Clone Repository

```bash
git clone https://github.com/<username>/chatbot-Dyah.git
cd chatbot-Dyah
```

### 2. Buat Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux / Mac
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Setup API Key

```bash
# Salin template environment
copy .env.example .env    # Windows
cp .env.example .env      # Linux/Mac

# Edit file .env dan isi GROQ_API_KEY
# Dapatkan API key gratis di: https://console.groq.com
```

Isi file `.env`:
```
GROQ_API_KEY=gsk_xxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

### 5. Jalankan Server

```bash
python backend.py
```

Server berjalan di: **http://localhost:8080**

### 6. Buka Frontend

Buka file `chatbot-widget.html` di browser, atau serve dengan:

```bash
# Python built-in server
python -m http.server 5500
# Buka: http://localhost:5500/chatbot-widget.html
```

---

## 🔌 API Endpoints

### `POST /tanya`
Kirim pertanyaan ke AI.

**Request:**
```json
{
  "pesan": "Rekomendasikan skincare untuk kulit berminyak",
  "riwayat": [
    {"role": "user", "content": "pesan sebelumnya"},
    {"role": "assistant", "content": "jawaban sebelumnya"}
  ]
}
```

**Response:**
```json
{
  "jawaban": "Untuk kulit berminyak, kamu bisa coba...",
  "tokens_used": 245,
  "response_time": 1.23
}
```

### `GET /health`
Cek status server.

```json
{
  "status": "ok",
  "model": "llama-3.3-70b-versatile",
  "timestamp": "2025-06-26T10:00:00",
  "api_key_set": true
}
```

---

## 🛠️ Tech Stack

- **Backend:** Python 3.10+, Flask 3.0, Flask-CORS
- **AI Model:** Llama 3.3-70B (via Groq API)
- **Frontend:** HTML5, CSS3 (CSS Variables, Flexbox, Grid), Vanilla JavaScript
- **Font:** Google Fonts — Poppins

---

## 📦 Dependencies

```
flask==3.0.3
flask-cors==4.0.1
groq==0.9.0
python-dotenv==1.0.1
```

---

## 🔐 Keamanan

- API Key disimpan di environment variable (`.env`), **tidak** di-commit ke Git
- Rate limiting per IP (30 request/menit)
- Input sanitization & validasi panjang pesan
- Riwayat percakapan dibatasi 20 pesan terakhir

---

## 👩‍💻 Developer

**Dyah** — Mahasiswa Politeknik SCI  
Dibuat untuk membantu pengguna Indonesia menemukan produk kecantikan yang tepat.

---

## 📄 Lisensi

MIT License — bebas digunakan dan dimodifikasi dengan mencantumkan kredit.

---

<p align="center">Dibuat dengan ♥ untuk kecantikanmu 💕</p>
