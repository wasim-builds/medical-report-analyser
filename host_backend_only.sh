#!/bin/bash
# Start FastAPI backend ONLY (for use with Vercel frontend)
cd backend
source venv/bin/activate 2>/dev/null || true
echo "Starting MediScan AI Backend Server..."
uvicorn app.main:app --host 0.0.0.0 --port 8001 &
SERVER_PID=$!

sleep 2 # Wait for server to start

echo "======================================================="
echo "🌍 Hosting Backend API online..."
echo "Your Vercel frontend will connect to this API."
echo "======================================================="

# Use localtunnel with a fixed subdomain so Vercel always knows where to find the API
npx localtunnel --port 8001 --subdomain mediscan-api-wasim

# Cleanup on exit
trap "kill $SERVER_PID" EXIT
wait
