#!/bin/bash
# Start FastAPI backend (which also serves the React frontend now)
cd backend
source venv/bin/activate 2>/dev/null || true
echo "Starting MediScan AI Server..."
uvicorn app.main:app --host 0.0.0.0 --port 8001 &
SERVER_PID=$!

sleep 2 # Wait for server to start

echo "======================================================="
echo "🌍 Hosting online..."
echo "Use the public URL below to share MediScan with everyone:"
echo "======================================================="

# Use localtunnel to expose port 8001 to the public internet
npx localtunnel --port 8001

# Cleanup on exit
trap "kill $SERVER_PID" EXIT
wait
