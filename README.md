# 🏥 MediScan AI — Medical Report Analyser

[![CI](https://github.com/wasim-builds/medical-report-analyser/actions/workflows/ci.yml/badge.svg)](https://github.com/wasim-builds/medical-report-analyser/actions)
[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-green.svg)](https://fastapi.tiangolo.com)
[![Gemini](https://img.shields.io/badge/AI-Gemini_2.0_Flash-orange.svg)](https://ai.google.dev)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> **Intelligent Medical Report Analyser** powered by Google Gemini 2.0 Flash. Upload PDFs, images, or text reports — get instant plain-English summaries, flagged abnormal values, and health recommendations.

---

## ✨ Features

| Feature | Details |
|---------|---------|
| 📄 **Multi-format** | PDF, PNG, JPG, TXT |
| 🔬 **60+ Lab Tests** | CBC, Lipid, Metabolic, Thyroid, Vitamins, Liver |
| ⚡ **Fast** | Gemini 2.0 Flash — sub-second AI inference |
| ⚠️ **Smart Flagging** | Pure Python logic — no AI calls for abnormal detection |
| 💬 **Plain English** | Patient-friendly summaries |
| 🔄 **Caching** | MD5-based dedup — same file = zero extra API calls |
| 🗑️ **Auto-expire** | Reports deleted after 24h (privacy) |
| 🐳 **Docker** | One-command deployment |

---

## 🚀 Quick Start

### 1. Get a Gemini API Key (Free)
Go to [Google AI Studio](https://aistudio.google.com/apikey) → Create API Key → **Free tier: 1500 requests/day**

### 2. Clone & Set Up
```bash
git clone https://github.com/wasim-builds/medical-report-analyser.git
cd medical-report-analyser/backend

cp .env.example .env
# Edit .env and add your GEMINI_API_KEY

pip install -r requirements.txt
```

### 3. Run
```bash
uvicorn app.main:app --reload
# Open http://localhost:8000
```

### 4. Docker (Alternative)
```bash
GEMINI_API_KEY=your_key docker compose up
```

---

## 🏗️ Architecture

```
Frontend (Vanilla JS SPA)
    ↓ HTTP/REST
FastAPI Backend
    ├── PDF Parser (PyMuPDF)          → Extract text locally
    ├── Gemini 2.0 Flash              → AI analysis (1 call/report)
    ├── Flagging Service (pure Python)→ Classify values (0 API calls)
    └── SQLite (SQLModel)             → Store reports & results
```

### Why Gemini 2.0 Flash?
- ✅ **Free tier**: 1,500 requests/day — users won't hit limits
- ✅ **Multimodal**: Handles PDFs, images, and text natively
- ✅ **Fast**: Designed for speed, not depth
- ✅ **Structured output**: Native JSON mode via `response_mime_type`

---

## 📁 Project Structure

```
medical-report-analyser/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app + static file serving
│   │   ├── config.py            # Env config
│   │   ├── database.py          # SQLite engine
│   │   ├── models/db.py         # ORM models (Report, Analysis, Metric)
│   │   ├── schemas/schemas.py   # Pydantic schemas
│   │   ├── routers/reports.py   # API endpoints
│   │   └── services/
│   │       ├── parser.py        # PDF/image/text parser
│   │       ├── gemini_service.py# AI analysis with retry
│   │       ├── flagging.py      # Abnormal value classification
│   │       └── reference_ranges.py # 60+ lab reference ranges
│   └── tests/                   # pytest test suite
├── frontend/
│   ├── index.html               # SPA
│   ├── css/styles.css           # Dark medical UI
│   └── js/app.js                # App controller
├── .github/workflows/ci.yml     # GitHub Actions
└── docker-compose.yml
```

---

## 🧪 Testing

```bash
cd backend
pytest tests/ -v
```

Tests cover:
- ✅ Flagging logic (all metric states)
- ✅ Parser (type detection, MD5, encoding)
- ✅ API endpoints (upload, list, get, delete)
- ✅ Edge cases (invalid files, oversized uploads)

---

## 🌐 Deployment

### Railway (Recommended — Free)
1. Connect this repo at [railway.app](https://railway.app)
2. Set `GEMINI_API_KEY` env var
3. Set root directory to `backend/`
4. Deploy 🚀

### Render
1. New Web Service → Connect repo
2. Root dir: `backend/`
3. Build: `pip install -r requirements.txt`
4. Start: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`

---

## ⚠️ Disclaimer

MediScan AI is for **informational purposes only** and does not constitute medical advice. Always consult a qualified healthcare professional for diagnosis and treatment.

---

## 📄 License

MIT License — see [LICENSE](LICENSE)

---

*Built with ❤️ using FastAPI + Gemini 2.0 Flash*
