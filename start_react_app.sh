#!/bin/bash
# Start backend
cd backend
source venv/bin/activate 2>/dev/null || true
echo "Starting Backend..."
uvicorn app.main:app --host 0.0.0.0 --port 8001 &
BACKEND_PID=$!

# Start frontend
cd ../frontend-react
echo "Starting React Frontend..."
npm run dev &
FRONTEND_PID=$!

echo "Both servers are running!"
echo "Backend: http://localhost:8001"
echo "Frontend: http://localhost:5173"
echo "Press Ctrl+C to stop both."

trap "kill $BACKEND_PID $FRONTEND_PID" EXIT
wait
