# 🏥 MediScan AI — Intelligent Medical Report & Prescription Analyser

[![CI](https://github.com/wasim-builds/medical-report-analyser/actions/workflows/ci.yml/badge.svg)](https://github.com/wasim-builds/medical-report-analyser/actions)
[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-green.svg)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-Vite-blue.svg)](https://react.dev)
[![Ollama](https://img.shields.io/badge/AI-Ollama_Local_LLM-purple.svg)](https://ollama.com)

> Upload PDFs, images, or text reports. Get instant plain-English summaries, flagged abnormal lab values, prescribed medicine extraction, and multi-language translations. 
> **Powered entirely by a local LLM via Ollama — zero API limits, zero data sent to the cloud.**

---

## ✨ Features

1. **🏥 Dual Mode Analysis**
   - **Lab Reports**: Extracts lab values, compares them to reference ranges, and highlights critical risks.
   - **Doctor Prescriptions**: Intelligently extracts medicine names, dosages, frequencies, and durations.
2. **🌍 Multi-Language Output**
   - Automatically translates AI summaries and medical recommendations into English, Spanish, French, Hindi, or Arabic directly via the LLM prompt.
3. **🖥️ 100% Local AI (Privacy First)**
   - Powered by Ollama (`llama3.2:3b` recommended). No cloud API keys needed.
4. **⚡ Smart Flagging (Zero AI cost)**
   - Medical reference ranges are hardcoded in pure Python. The AI only extracts the data; Python flags the abnormal values instantly.
5. **🚀 Fast & Modern UI**
   - React + Vite frontend with glass-morphism dark mode, real-time polling, and responsive dashboards.

---

## 🏗️ Architecture

```
React Frontend (Vite) → FastAPI Backend (Python)
                             ↓
             [ PyMuPDF extracts text locally ]
                             ↓
     [ Ollama Local LLM formats text to JSON & Translates ]
                             ↓
    [ Python Flagging Engine detects abnormal lab values ]
                             ↓
                [ SQLite Database stores results ]
```

---

## 🚀 Quick Start (Local Machine)

The best way to run MediScan AI is locally, as free cloud providers do not offer enough RAM to run AI models.

### 1. Install & Run Ollama
```bash
# Install Ollama
curl -fsSL https://ollama.com/install.sh | sudo sh

# Pull the recommended model (Requires ~2GB RAM)
ollama pull llama3.2:3b
```

### 2. Start the Application
```bash
git clone https://github.com/wasim-builds/medical-report-analyser.git
cd medical-report-analyser

# Install backend dependencies
cd backend && python -m venv venv && source venv/bin/activate
pip install -r requirements.txt

# Install frontend dependencies and build
cd ../frontend-react && npm install && npm run build

# Go back to root and start both servers!
cd ..
./start_react_app.sh
```

**Frontend**: `http://localhost:5173`
**Backend API**: `http://localhost:8001`

---

## 🌍 Hosting Online (Deployment Guide)

### Approach 1: The "LocalTunnel" Method (Recommended for Free sharing)
Because hosting an AI model requires expensive GPUs or high RAM, the best way to share this project is to host it on your local machine and tunnel it to the internet.

Simply run:
```bash
./host_online.sh
```
*This starts the backend (which also serves the compiled React app) and exposes port 8001 to a public `loca.lt` URL. Anyone with the link can use the app, and it utilizes your local computer's RAM to run the AI!*

### Approach 2: VPS Deployment (Production)
If you want to permanently deploy this online, **do not use free tiers like Render or Railway** (they will crash due to Out-Of-Memory errors). 

You need a VPS (like DigitalOcean, Hetzner, or AWS EC2) with **at least 4GB of RAM**.
```bash
# On your VPS, run Docker Compose:
OLLAMA_MODEL=llama3.2:3b docker compose up -d
```
*Docker will automatically spin up the Ollama sidecar, pull the model, and connect the FastAPI container to it.*

---

## 📁 Project Structure

* `/backend` — FastAPI server, SQLite ORM (SQLModel), AI logic, and PyMuPDF parsers.
* `/frontend-react` — React Vite application, CSS styles, and Lucide icons.
* `/sample_reports` — Mock medical data (CBC, Lipid, Metabolic, Prescriptions) for testing.

---
*Built with ❤️ for privacy-first healthcare.*
