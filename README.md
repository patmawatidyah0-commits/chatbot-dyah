# ✨ Dyah Beauty AI — Chatbot Kecantikan Berbasis AI

<p align="center">
  <img src="https://img.shields.io/badge/Mata%20Kuliah-Artificial%20Intelligence-pink?style=flat-square"/>
  <img src="https://img.shields.io/badge/Semester-4-purple?style=flat-square"/>
  <img src="https://img.shields.io/badge/Groq%20API-Llama%203.3--70B-orange?style=flat-square"/>
  <img src="https://img.shields.io/badge/Python-Flask-blue?style=flat-square"/>
</p>

> **UAS Artificial Intelligence – Semester 4**  
> Dosen: Ade Bani Riyan, M.Kom  
> Mahasiswa: Dyah

---

## 🎯 Latar Belakang & Tujuan

Banyak pengguna, terutama perempuan muda, kesulitan menentukan produk skincare dan makeup yang cocok untuk jenis kulit mereka. Informasi di internet seringkali membingungkan dan tidak personal.

**Dyah Beauty AI** hadir sebagai solusi: chatbot berbasis AI yang berperan seperti seorang beauty expert pribadi — memberikan rekomendasi yang personal, akurat, dan mudah dipahami, tersedia 24/7 secara gratis.

---

## 🤖 Implementasi AI dengan Groq API

### Model yang Digunakan
**Llama 3.3-70B-Versatile** via Groq API

Alasan pemilihan:
- Kemampuan pemahaman bahasa Indonesia yang baik
- Respons cepat (~1-2 detik) berkat Groq's LPU hardware
- Gratis untuk development/testing
- Context window besar untuk percakapan panjang

### Cara Integrasi

```
User → Frontend (HTML/JS) → POST /tanya → Flask Backend → Groq API → Jawaban AI → User
```

```python
# Contoh pemanggilan Groq API di backend.py
response = client.chat.completions.create(
    model="llama-3.3-70b-versatile",
    messages=[
        {"role": "system", "content": SYSTEM_PROMPT},  # Instruksi persona AI
        {"role": "user",   "content": pesan_pengguna}
    ],
    max_tokens=1024,
    temperature=0.55,
    top_p=0.9,
    frequency_penalty=0.1
)
jawaban = response.choices[0].message.content
```

### Parameter AI & Alasannya

| Parameter | Nilai | Alasan |
|-----------|-------|--------|
| `temperature` | 0.55 | Sedikit kreatif tapi tetap akurat & konsisten |
| `max_tokens` | 1024 | Jawaban cukup panjang dan detail |
| `top_p` | 0.9 | Variasi kata yang natural |
| `frequency_penalty` | 0.1 | Mengurangi pengulangan kata |

### System Prompt
System prompt (~4.000 karakter) mendefinisikan:
- **Persona**: Beauty expert yang ramah, supportif, dan informatif
- **Domain knowledge**: Panduan 6 jenis kulit, urutan skincare, tabel bahan aktif
- **Rekomendasi produk**: Brand lokal Indonesia (Somethinc, Avoskin, Skintific, dll)
- **Batasan**: Sarankan dokter untuk masalah kulit serius, hindari produk berbahaya

---

## 🌸 Fitur Aplikasi

| Fitur | Deskripsi |
|-------|-----------|
| 💬 **Chatbot AI** | Real-time chat dengan Llama 3.3-70B, mendukung riwayat percakapan |
| 🔍 **Skin Quiz** | 4 pertanyaan → analisis jenis kulit → rekomendasi awal |
| 💡 **Tips Harian** | Tips kecantikan otomatis rotasi tiap hari |
| 🌙 **Dark Mode** | Toggle tema gelap/terang, tersimpan di localStorage |
| 📱 **Responsive** | Optimal di semua ukuran layar |

---

## 🗂️ Struktur Project

```
chatbot-Dyah/
├── backend.py          # Flask API + integrasi Groq API
├── chatbot-widget.html # Frontend single-page application
├── requirements.txt    # Python dependencies
├── .env                # API key (tidak di-commit ke Git)
├── .env.example        # Template environment variables
├── .gitignore          # Git ignore rules
└── README.md           # Dokumentasi ini
```

---

## 🚀 Cara Menjalankan

### 1. Install Dependencies
```bash
pip install flask flask-cors groq python-dotenv
```

### 2. Setup API Key
Buat file `.env`:
```
GROQ_API_KEY=gsk_xxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```
Dapatkan API key gratis di: **https://console.groq.com**

### 3. Jalankan Server
```bash
python backend.py
```

### 4. Buka Aplikasi
Buka browser → **http://localhost:8080**

---

## 🔌 API Endpoints

| Method | Endpoint | Fungsi |
|--------|----------|--------|
| GET | `/` | Halaman utama aplikasi |
| POST | `/tanya` | Kirim pertanyaan ke AI |
| POST | `/skin-quiz` | Analisis jenis kulit |
| GET | `/tips-harian` | Tips kecantikan hari ini |
| GET | `/health` | Status server |
| GET | `/info-ai` | **Dokumentasi implementasi AI** |

---

## 🔐 Keamanan & Best Practices

- API Key disimpan di `.env`, tidak pernah di-commit ke Git
- Rate limiting per IP: 30 request/menit
- Input sanitization & validasi panjang pesan (maks 2000 karakter)
- Riwayat percakapan dibatasi 20 pesan (efisiensi token)
- Error handling bertingkat (API error, network error, timeout)

---

## 🛠️ Tech Stack

- **Backend**: Python 3.10+, Flask 3.0, Flask-CORS
- **AI**: Groq API — Llama 3.3-70B-Versatile
- **Frontend**: HTML5, CSS3 (CSS Variables, Grid, Flexbox), Vanilla JavaScript
- **Font**: Google Fonts — Poppins

---

## 📋 Presentasi UAS

Materi yang siap dijelaskan:
- ✅ Latar belakang & tujuan aplikasi
- ✅ Permasalahan yang diselesaikan AI (rekomendasi kecantikan personal)
- ✅ Integrasi Groq API (lihat `backend.py` baris 292-370)
- ✅ Demo fitur: chatbot, skin quiz, tips harian
- ✅ Struktur project & source code
- ✅ System prompt & parameter model
- ✅ Kendala & solusi (CORS → serve HTML dari Flask)

**Dokumentasi API lengkap**: http://localhost:8080/info-ai

---

<p align="center">Dibuat dengan ♥ untuk UAS AI Semester 4 💕</p>
