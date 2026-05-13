#!/usr/bin/env bash
# setup_mac.sh — One-shot setup for GreenLight on macOS
# Run: chmod +x setup_mac.sh && ./setup_mac.sh
set -euo pipefail

cd "$(dirname "$0")"

# Use the venv python/pip directly — avoids "source activate" path issues on macOS
VENV_DIR="$(pwd)/.venv"
PY="$VENV_DIR/bin/python3"
PIP="$VENV_DIR/bin/pip"

echo "=== GreenLight Mac Setup ==="

# 1. Create virtual environment
if [ ! -d "$VENV_DIR" ]; then
    echo "[1/5] Creating virtual environment..."
    python3 -m venv "$VENV_DIR"
else
    echo "[1/5] Virtual environment already exists."
fi

# 2. Install dependencies
echo "[2/5] Installing dependencies..."
"$PIP" install --upgrade pip setuptools wheel
"$PIP" install -e ".[mac,dev]"

# 3. Download YOLOv8n model
if [ ! -f "models/yolov8n.pt" ]; then
    echo "[3/5] Downloading YOLOv8n model..."
    "$PY" -c "
from ultralytics import YOLO
model = YOLO('yolov8n.pt')
print('Model loaded successfully')
"
    # ultralytics downloads to the current directory by default
    if [ -f "yolov8n.pt" ]; then
        mv yolov8n.pt models/yolov8n.pt
    fi
    echo "Model saved to models/yolov8n.pt"
else
    echo "[3/5] Model already exists at models/yolov8n.pt"
fi

# 4. Download a short dashcam video with traffic lights
if [ ! -f "assets/dashcam.mp4" ]; then
    echo "[4/5] Downloading sample dashcam video..."
    # Pexels free-license dashcam clip (traffic lights visible)
    "$PY" -c "
import urllib.request

# Short traffic/driving clip from Pexels (free license)
url = 'https://videos.pexels.com/video-files/2053100/2053100-sd_640_360_30fps.mp4'
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
print(f'Downloading from {url}...')
with urllib.request.urlopen(req) as resp, open('assets/dashcam.mp4', 'wb') as f:
    f.write(resp.read())
print('Saved to assets/dashcam.mp4')
"
else
    echo "[4/5] Dashcam video already exists at assets/dashcam.mp4"
fi

# 5. Run tests
echo "[5/5] Running tests..."
"$PY" -m pytest tests/ -v

echo ""
echo "=== Setup complete! ==="
echo ""
echo "To run against the dashcam video:"
echo "  .venv/bin/greenlight --camera assets/dashcam.mp4 --log --debug"
echo ""
echo "To run against your Mac webcam:"
echo "  .venv/bin/greenlight --log --debug"
