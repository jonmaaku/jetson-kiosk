# Gesture-Controlled Kiosk POS System

A production-ready self-checkout kiosk system with gesture-based control, YOLO product detection, and text-to-speech feedback.

## Features

### Gesture Control (MediaPipe Hands)
- **Open Hand → Fist**: Toggle POS scanning mode
- First gesture: Starts item detection
- Second gesture: Stops detection and announces total via TTS

### Product Detection (YOLO)
- Real-time grocery item detection
- Automatic cart population
- Duplicate detection cooldown (2 seconds)

### Text-to-Speech (pyttsx3)
- Announces "How much is the total amount?" when scanning stops
- Runs asynchronously to avoid blocking

### Minimalist POS UI
- Clean, modern interface with Inter font
- No manual editing - scan-only operation
- Displays: Item name, unit price, quantity, item total
- Bottom summary: Total items and total amount
- Beep sound on successful item scan

## System Requirements

### Hardware
- USB Camera (720p+ recommended)
- Display for kiosk operation
- Audio output for TTS and beep sounds

### Software
- Python 3.8+
- CUDA-capable GPU (recommended for YOLO)

## Installation

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/macOS
# or
.\venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt
```

## Quick Start

```bash
# Start the server
python server.py

# Access in browser
# http://localhost:8000
```

## Project Structure

```
jetson-kiosk/
├── server.py           # FastAPI backend with gesture detection
├── requirements.txt    # Python dependencies
├── web/
│   ├── index.html      # Redirect to POS
│   └── pos.html        # Minimalist POS interface
├── public/
│   └── beep-08b.wav    # Scan beep sound
└── weights/
    └── v4dataset_yolo11n_best.pt  # YOLO model
```

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/video_feed` | GET | MJPEG video stream with annotations |
| `/api/status` | GET | Current POS status, cart, and gesture info |
| `/api/cart` | GET | Current cart contents |
| `/api/cart/clear` | POST | Clear the cart |
| `/api/products` | GET | List all products and prices |
| `/api/info` | GET | System information |
| `/health` | GET | Health check |

## Gesture Instructions

1. **To Start Scanning**: Show open hand to camera, then make a fist
2. **To Stop Scanning**: Repeat the same gesture (open hand → fist)
3. When scanning stops, the system announces the total via TTS

## Configuration

Configuration flags in `server.py`:

```python
CONFIG = {
    "camera_index": 0,              # Camera device index
    "frame_width": 1280,            # Video width
    "frame_height": 720,            # Video height
    "frame_rate": 30,               # FPS
    "product_confidence": 0.5,      # YOLO confidence threshold
    "gesture_cooldown": 1.5,        # Seconds between gesture activations
    "detection_cooldown": 2.0,      # Seconds before re-detecting same item
    "tts_phrase": "How much is the total amount?",  # TTS announcement
}
```

## Dependencies

- **FastAPI**: Web framework
- **OpenCV**: Camera capture and image processing
- **MediaPipe**: Hand gesture recognition
- **Ultralytics**: YOLO object detection
- **pyttsx3**: Text-to-speech engine

## License

MIT License
