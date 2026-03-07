#!/bin/bash
cd /opt/bharatchef/backend
pkill -f uvicorn
sleep 2
nohup /opt/bharatchef/venv/bin/python -m uvicorn main:app --host 0.0.0.0 --port 8000 > /opt/bharatchef/logs/api.log 2>&1 &
echo "API started"
