# 🏥 MediScan AI — Medical Report Analyser

[![CI](https://github.com/wasim-builds/medical-report-analyser/actions/workflows/ci.yml/badge.svg)](https://github.com/wasim-builds/medical-report-analyser/actions)
[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-green.svg)](https://fastapi.tiangolo.com)
[![Ollama](https://img.shields.io/badge/AI-Ollama_Local_LLM-purple.svg)](https://ollama.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> **Intelligent Medical Report Analyser** — Upload PDFs, images, or text reports and get instant plain-English summaries, flagged abnormal values, and recommendations. Powered by a **local LLM via Ollama** — no API keys, no rate limits, no data sent to the cloud.

---

## ✨ Features

| Feature | Details |
|---------|---------|
| 📄 **Multi-format** | PDF, PNG, JPG, TXT |
| 🔬 **60+ Lab Tests** | CBC, Lipid, Metabolic, Thyroid, Vitamins, Liver |
| 🖥️ **100% Local AI** | Ollama LLM — no API limits, no cloud dependency |
| ⚠️ **Smart Flagging** | Pure Python — 0 AI calls for abnormal detection |
| 💬 **Plain English** | Patient-friendly summaries |
| 🔄 **MD5 Caching** | Same file = zero repeat AI calls |
| 🔒 **Private** | Nothing leaves your machine |
| 🐳 **Docker** | One-command deployment |

---

## 🚀 Quick Start

### 1. Install Ollama
```bash
curl -fsSL https://ollama.com/install.sh | sudo sh
```

### 2. Pull a Model
```bash
# Recommended (fast, 2GB RAM)
ollama pull llama3.2:3b

# Better quality (5GB RAM)
ollama pull llama3.1:8b

# Tiny (1.5GB RAM)
ollama pull gemma2:2b
```

### 3. Clone & Run
```bash
git clone https://github.com/wasim-builds/medical-report-analyser.git
cd medical-report-analyser/backend

pip install -r requirements.txt

# Start Ollama (if not already running)
ollama serve &

# Start the app
uvicorn app.main:app --reload
# Open http://localhost:8000
```

### 4. Docker (All-in-one)
```bash
OLLAMA_MODEL=llama3.2:3b docker compose up
```

---

## 🧠 Model Selection Guide

| Model | RAM | Speed | Quality | Command |
|-------|-----|-------|---------|---------|
| `gemma2:2b` | 1.5 GB | ⚡⚡⚡ | Good | `ollama pull gemma2:2b` |
| `llama3.2:3b` | 2 GB | ⚡⚡⚡ | Good | `ollama pull llama3.2:3b` |
| `phi3:mini` | 2 GB | ⚡⚡⚡ | Good | `ollama pull phi3:mini` |
| `mistral:7b` | 4 GB | ⚡⚡ | Better | `ollama pull mistral:7b` |
| `llama3.1:8b` | 5 GB | ⚡⚡ | Best | `ollama pull llama3.1:8b` |

Set your model in `.env`:
```env
OLLAMA_MODEL=llama3.2:3b
OLLAMA_HOST=http://localhost:11434
```

---

## 🏗️ Architecture

```
User uploads PDF/Image/Text
         ↓
  FastAPI (async background task)
         ↓
  MD5 hash → Cache check → instant if already seen
         ↓
  PyMuPDF extracts text locally (fast, no AI)
         ↓
  Ollama Local LLM → Structured JSON output
  (zero API calls, zero rate limits, offline-capable)
         ↓
  Pure-Python flagging (60+ WHO reference ranges)
  (zero AI calls for abnormal detection)
         ↓
  SQLite stores Report + Analysis + Metrics
         ↓
  Frontend polls every 2s → Renders results
```

### Why Ollama (Local Model)?
- ✅ **Zero rate limits** — your hardware, your rules
- ✅ **Zero API costs** — completely free forever
- ✅ **Privacy** — no data sent anywhere
- ✅ **Offline capable** — works without internet after model download
- ✅ **JSON format mode** — reliable structured output

---

## 📁 Project Structure

```
medical-report-analyser/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI + health/model endpoints
│   │   ├── config.py            # Env config (OLLAMA_HOST, OLLAMA_MODEL)
│   │   ├── database.py          # SQLite engine
│   │   ├── models/db.py         # ORM models
│   │   ├── schemas/schemas.py   # Pydantic schemas
│   │   ├── routers/reports.py   # REST API endpoints
│   │   └── services/
│   │       ├── gemini_service.py # → Ollama local LLM service
│   │       ├── parser.py         # PDF/text/image parser
│   │       ├── flagging.py       # Abnormal value classifier (pure Python)
│   │       └── reference_ranges.py # 60+ lab reference ranges
│   └── tests/                   # pytest test suite
├── frontend/                    # Vanilla JS SPA
├── .github/workflows/ci.yml     # GitHub Actions CI
└── docker-compose.yml
```

---

## 🧪 Testing

```bash
cd backend
pytest tests/ -v
```

---

## 🌐 Deployment

### With Ollama on same server
```bash
ollama serve &
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### Docker Compose (recommended)
```bash
OLLAMA_MODEL=llama3.2:3b docker compose up -d
```

### Remote Ollama server
```env
OLLAMA_HOST=http://your-ollama-server:11434
OLLAMA_MODEL=llama3.1:8b
```

---

## ⚠️ Disclaimer

MediScan AI is for **informational purposes only** and does not constitute medical advice. Always consult a qualified healthcare professional for diagnosis and treatment.

---

*Built with ❤️ using FastAPI + Ollama (local LLM — no API limits)*
