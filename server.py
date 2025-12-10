"""
Optimized Gesture-Controlled Kiosk POS System
- MediaPipe Hands for gesture recognition (open hand -> fist sequence)
- YOLO for product detection
- pyttsx3 for text-to-speech
"""

from __future__ import annotations

import logging
import threading
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import cv2
import numpy as np
from fastapi import FastAPI
from fastapi.responses import HTMLResponse, JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles

# ---------------------------------------------------------------------------
# Optional Imports
# ---------------------------------------------------------------------------
try:
    from ultralytics import YOLO
    YOLO_AVAILABLE = True
except ImportError:
    YOLO_AVAILABLE = False
    logging.warning("Ultralytics YOLO not installed. Install with: pip install ultralytics")

try:
    import mediapipe as mp
    MEDIAPIPE_AVAILABLE = True
except ImportError:
    MEDIAPIPE_AVAILABLE = False
    logging.warning("MediaPipe not installed. Install with: pip install mediapipe")

try:
    import pyttsx3
    TTS_AVAILABLE = True
except ImportError:
    TTS_AVAILABLE = False
    logging.warning("pyttsx3 not installed. Install with: pip install pyttsx3")

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# ---------------------------------------------------------------------------
# FastAPI App
# ---------------------------------------------------------------------------
app = FastAPI(title="Gesture Controlled Kiosk POS")

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
CONFIG = {
    "camera_index": 0,
    "frame_width": 1280,
    "frame_height": 720,
    "frame_rate": 30,
    "product_model_path": Path("weights") / "v4dataset_yolo11n_best.pt",
    "product_confidence": 0.5,
    "product_iou": 0.45,
    "product_input_size": 640,
    "gesture_cooldown": 1.5,  # Seconds between gesture activations
    "detection_cooldown": 2.0,  # Seconds before same item can be re-detected
    "tts_phrase": "How much is the total amount?",
}

# Product database with prices
PRODUCT_DATABASE: Dict[str, Dict[str, float]] = {
    "coffee_nescafe": {"name": "Nescafe Coffee", "price": 8.00, "category": "Beverages"},
    "coffee_kopiko": {"name": "Kopiko Coffee", "price": 8.50, "category": "Beverages"},
    "Lucky-Me-Pancit-Canton": {"name": "Lucky Me Pancit Canton", "price": 15.75, "category": "Food"},
    "Coke-in-can": {"name": "Coke in Can", "price": 35.25, "category": "Beverages"},
    "Alaska-Milk": {"name": "Alaska Milk", "price": 90.50, "category": "Dairy"},
    "Century-Tuna": {"name": "Century Tuna", "price": 30.00, "category": "Canned Goods"},
    "VCut-Spicy-Barbeque": {"name": "V-Cut Spicy Barbeque", "price": 60.00, "category": "Snacks"},
    "Selecta-Cornetto": {"name": "Selecta Cornetto", "price": 21.50, "category": "Desserts"},
    "Nestle-Yogurt": {"name": "Nestle Yogurt", "price": 20.00, "category": "Dairy"},
    "Femme-Bathroom-Tissue": {"name": "Femme Bathroom Tissue", "price": 15.75, "category": "Household"},
    "Maya-Champorado": {"name": "Maya Champorado", "price": 55.25, "category": "Food"},
    "JnJ-Potato-Chips": {"name": "JnJ Potato Chips", "price": 46.50, "category": "Snacks"},
    "Nivea-Deodorant": {"name": "Nivea Deodorant", "price": 169.00, "category": "Personal Care"},
    "UFC-Canned-Mushroom": {"name": "UFC Canned Mushroom", "price": 49.75, "category": "Canned Goods"},
    "Libbys-Vienna-Sausage-can": {"name": "Libby's Vienna Sausage", "price": 58.50, "category": "Canned Goods"},
    "Stik-O": {"name": "Stik-O", "price": 78.50, "category": "Snacks"},
    "NissinCupNoodles": {"name": "Nissin Cup Noodles", "price": 55.00, "category": "Food"},
    "Dewberry-Strawberry": {"name": "Dewberry Strawberry", "price": 10.75, "category": "Snacks"},
    "Smart-C": {"name": "Smart C", "price": 55.25, "category": "Beverages"},
    "Pineapple-juice-can": {"name": "Pineapple Juice Can", "price": 30.50, "category": "Beverages"},
    "Nestle-Chuckie": {"name": "Nestle Chuckie", "price": 29.00, "category": "Dairy"},
    "Delight-Probiotic-Drink": {"name": "Delight Probiotic Drink", "price": 40.25, "category": "Dairy"},
    "Summit-Drinking-Water": {"name": "Summit Drinking Water", "price": 15.50, "category": "Beverages"},
    "almond_milk": {"name": "Almond Milk", "price": 101.00, "category": "Dairy"},
    "Piknik": {"name": "Piknik", "price": 56.50, "category": "Snacks"},
    "Rambutan": {"name": "Rambutan", "price": 55.00, "category": "Fruits"},
    "HS-Shampoo": {"name": "Head & Shoulders Shampoo", "price": 120.50, "category": "Personal Care"},
    "irish-spring-soap": {"name": "Irish Spring Soap", "price": 45.25, "category": "Personal Care"},
    "c2_na_green": {"name": "C2 Green Tea", "price": 25.00, "category": "Beverages"},
    "colgate_toothpaste": {"name": "Colgate Toothpaste", "price": 108.50, "category": "Personal Care"},
    "555-sardines": {"name": "555 Sardines", "price": 19.00, "category": "Canned Goods"},
    "meadows-truffle": {"name": "Meadows Truffle", "price": 87.00, "category": "Snacks"},
    "double-black": {"name": "Double Black Coffee", "price": 401.50, "category": "Beverages"},
    "NongshimCupNoodles": {"name": "Nongshim Cup Noodles", "price": 45.75, "category": "Food"},
}

# ---------------------------------------------------------------------------
# Runtime State
# ---------------------------------------------------------------------------
camera: Optional[cv2.VideoCapture] = None
product_model: Optional["YOLO"] = None
mp_hands: Optional[object] = None
hands_detector: Optional[object] = None
tts_engine: Optional[object] = None

# POS State
pos_active = False
last_gesture_time = 0.0
gesture_state = "idle"  # idle, open_detected, waiting_fist
last_open_hand_time = 0.0

# Detection state
last_product_detections: List[Dict] = []
last_gesture_info: Dict = {"gesture": None, "pos_active": False}
last_inference_time: float = 0.0

# Cart state
cart_items: Dict[str, Dict] = {}  # {class_name: {name, price, category, quantity, last_detected}}

# Track items added this frame for beep notification
items_added_this_frame: List[str] = []


BASE_DIR = Path(__file__).resolve().parent
WEB_DIR = BASE_DIR / "web"

# ---------------------------------------------------------------------------
# TTS Functions
# ---------------------------------------------------------------------------
def init_tts():
    """Initialize text-to-speech engine."""
    global tts_engine
    if not TTS_AVAILABLE:
        return
    try:
        tts_engine = pyttsx3.init()
        tts_engine.setProperty('rate', 150)
        tts_engine.setProperty('volume', 1.0)
        logger.info("TTS engine initialized")
    except Exception as e:
        logger.error(f"Failed to initialize TTS: {e}")
        tts_engine = None


def speak_async(text: str):
    """Speak text in a separate thread to avoid blocking."""
    if tts_engine is None:
        logger.warning("TTS engine not available")
        return
    
    def _speak():
        try:
            tts_engine.say(text)
            tts_engine.runAndWait()
        except Exception as e:
            logger.error(f"TTS error: {e}")
    
    thread = threading.Thread(target=_speak, daemon=True)
    thread.start()


# ---------------------------------------------------------------------------
# MediaPipe Gesture Detection
# ---------------------------------------------------------------------------
def init_mediapipe():
    """Initialize MediaPipe Hands detector."""
    global mp_hands, hands_detector
    if not MEDIAPIPE_AVAILABLE:
        return
    try:
        mp_hands = mp.solutions.hands
        hands_detector = mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.5
        )
        logger.info("MediaPipe Hands initialized")
    except Exception as e:
        logger.error(f"Failed to initialize MediaPipe: {e}")


def is_fist(hand_landmarks) -> bool:
    """Detect if hand is making a fist gesture."""
    if hand_landmarks is None:
        return False
    
    # Get finger tip and pip landmarks
    # Fingers: thumb(4), index(8), middle(12), ring(16), pinky(20)
    # PIPs: thumb(3), index(6), middle(10), ring(14), pinky(18)
    
    tips = [8, 12, 16, 20]  # Index, middle, ring, pinky tips
    pips = [6, 10, 14, 18]  # Corresponding PIPs
    
    fingers_closed = 0
    for tip_idx, pip_idx in zip(tips, pips):
        tip = hand_landmarks.landmark[tip_idx]
        pip = hand_landmarks.landmark[pip_idx]
        # Finger is closed if tip is below (higher y) pip
        if tip.y > pip.y:
            fingers_closed += 1
    
    # Check thumb separately (x-axis comparison for right hand)
    thumb_tip = hand_landmarks.landmark[4]
    thumb_ip = hand_landmarks.landmark[3]
    thumb_closed = abs(thumb_tip.x - thumb_ip.x) < 0.05
    
    return fingers_closed >= 3 and thumb_closed


def is_open_hand(hand_landmarks) -> bool:
    """Detect if hand is open (all fingers extended)."""
    if hand_landmarks is None:
        return False
    
    tips = [8, 12, 16, 20]
    pips = [6, 10, 14, 18]
    
    fingers_open = 0
    for tip_idx, pip_idx in zip(tips, pips):
        tip = hand_landmarks.landmark[tip_idx]
        pip = hand_landmarks.landmark[pip_idx]
        # Finger is open if tip is above (lower y) pip
        if tip.y < pip.y:
            fingers_open += 1
    
    return fingers_open >= 4


def detect_gesture_sequence(frame: np.ndarray) -> Tuple[str, bool]:
    """
    Detect open hand -> fist gesture sequence.
    Returns: (gesture_name, trigger_activated)
    """
    global gesture_state, last_open_hand_time, pos_active, last_gesture_time
    
    if hands_detector is None:
        return ("none", False)
    
    current_time = time.time()
    
    # Check cooldown
    if current_time - last_gesture_time < CONFIG["gesture_cooldown"]:
        return ("cooldown", False)
    
    # Convert BGR to RGB for MediaPipe
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands_detector.process(rgb_frame)
    
    if not results.multi_hand_landmarks:
        # No hand detected - reset state after timeout
        if gesture_state == "open_detected" and current_time - last_open_hand_time > 2.0:
            gesture_state = "idle"
        return ("none", False)
    
    hand_landmarks = results.multi_hand_landmarks[0]
    
    if gesture_state == "idle":
        if is_open_hand(hand_landmarks):
            gesture_state = "open_detected"
            last_open_hand_time = current_time
            return ("open_hand", False)
    
    elif gesture_state == "open_detected":
        if is_fist(hand_landmarks):
            # Gesture sequence completed!
            gesture_state = "idle"
            last_gesture_time = current_time
            
            # Toggle POS mode
            pos_active = not pos_active
            
            print("POS Active" if pos_active else "POS Inactive")
            if not pos_active:
                # POS stopped - trigger TTS
                # Calculate total amount
                cart_summary = get_cart_summary()
                total_amount = cart_summary.get("total_price", 0.0)
                speak_async(f"Your total is {total_amount:.2f} pesos.")
                
            
            return ("fist", True)
        
        elif not is_open_hand(hand_landmarks):
            # Hand changed but not to fist - timeout check
            if current_time - last_open_hand_time > 2.0:
                gesture_state = "idle"
    
    return (gesture_state, False)


# ---------------------------------------------------------------------------
# YOLO Product Detection
# ---------------------------------------------------------------------------
def load_product_model() -> Optional["YOLO"]:
    """Load YOLO product detection model."""
    if not YOLO_AVAILABLE:
        return None
    
    model_path = CONFIG["product_model_path"]
    if not model_path.exists():
        logger.warning(f"Product model not found at {model_path}")
        return None
    
    try:
        logger.info(f"Loading product model from {model_path}")
        return YOLO(str(model_path))
    except Exception as e:
        logger.error(f"Failed to load product model: {e}")
        return None


def ensure_models():
    """Ensure all models are loaded."""
    global product_model
    if product_model is None:
        product_model = load_product_model()


def detect_products(frame: np.ndarray) -> Tuple[List[Dict], float]:
    """Detect products in frame using YOLO."""
    ensure_models()
    
    if product_model is None:
        return [], 0.0
    
    start = time.perf_counter()
    
    try:
        results = product_model(
            frame,
            conf=CONFIG["product_confidence"],
            iou=CONFIG["product_iou"],
            imgsz=CONFIG["product_input_size"],
            verbose=False,
        )[0]
    except Exception as e:
        logger.error(f"Product detection failed: {e}")
        return [], 0.0
    
    detections: List[Dict] = []
    
    if results.boxes is not None:
        for box in results.boxes:
            class_id = int(box.cls[0])
            class_name = results.names.get(class_id, "") if hasattr(results, "names") else ""
            product_info = PRODUCT_DATABASE.get(class_name)
            if not product_info:
                continue
            
            x1, y1, x2, y2 = map(int, box.xyxy[0])
            confidence = float(box.conf[0])
            
            detections.append({
                "name": product_info["name"],
                "price": float(product_info["price"]),
                "category": product_info.get("category", "Unknown"),
                "class_name": class_name,
                "confidence": round(confidence, 4),
                "bbox": [x1, y1, x2, y2],
            })
    
    inference_time = time.perf_counter() - start
    return detections, inference_time


# ---------------------------------------------------------------------------
# Cart Management
# ---------------------------------------------------------------------------
def add_to_cart(detection: Dict) -> bool:
    """Add detected item to cart. Returns True if item was added (not duplicate)."""
    global cart_items
    
    class_name = detection["class_name"]
    current_time = time.time()
    
    if class_name in cart_items:
        last_detected = cart_items[class_name].get("last_detected", 0)
        cart_items[class_name]["last_detected"] = current_time

        if current_time - last_detected < CONFIG["detection_cooldown"]:
            return False  # Still in cooldown
        cart_items[class_name]["quantity"] += 1
        cart_items[class_name]["last_detected"] = current_time
    else:
        cart_items[class_name] = {
            "detection_order": len(cart_items) + 1,
            "name": detection["name"],
            "price": detection["price"],
            "category": detection["category"],
            "quantity": 1,
            "last_detected": current_time,
        }
    
    return True


def get_cart_summary() -> Dict:
    """Get current cart summary."""
    items = []
    total_items = 0
    total_price = 0.0
    cart_items_sorted = dict(sorted(cart_items.items(), key=lambda x: x[1]["detection_order"], reverse=True))
    for class_name, item in cart_items_sorted.items():
        item_total = item["price"] * item["quantity"]
        items.append({
            "name": item["name"],
            "price": item["price"],
            "category": item["category"],
            "quantity": item["quantity"],
            "item_total": round(item_total, 2),
        })
        total_items += item["quantity"]
        total_price += item_total
    
    return {
        "items": items,
        "total_items": total_items,
        "total_price": round(total_price, 2),
    }


def clear_cart():
    """Clear all items from cart."""
    global cart_items
    cart_items = {}


# ---------------------------------------------------------------------------
# Camera Functions
# ---------------------------------------------------------------------------
def get_camera() -> cv2.VideoCapture:
    """Initialize and return camera object."""
    global camera
    
    if camera is None or not camera.isOpened():
        camera = cv2.VideoCapture(CONFIG["camera_index"])
        camera.set(cv2.CAP_PROP_FRAME_WIDTH, CONFIG["frame_width"])
        camera.set(cv2.CAP_PROP_FRAME_HEIGHT, CONFIG["frame_height"])
        camera.set(cv2.CAP_PROP_FPS, CONFIG["frame_rate"])
        
        if not camera.isOpened():
            raise RuntimeError("Unable to open camera")
        
        logger.info(f"Camera opened at {CONFIG['frame_width']}x{CONFIG['frame_height']} @ {CONFIG['frame_rate']}fps")
    
    return camera


def annotate_frame(frame: np.ndarray, detections: List[Dict], gesture: str, pos_active: bool) -> np.ndarray:
    """Annotate frame with detection boxes and status."""
    annotated = frame.copy()
    h, w = annotated.shape[:2]
    
    # Draw POS status
    status_text = "POS: ACTIVE" if pos_active else "POS: IDLE"
    status_color = (0, 255, 0) if pos_active else (100, 100, 100)
    cv2.putText(annotated, status_text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, status_color, 2)
    
    # Draw gesture state
    if gesture and gesture != "none":
        gesture_text = f"Gesture: {gesture.replace('_', ' ').title()}"
        cv2.putText(annotated, gesture_text, (10, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 201, 71), 2)
    
    # Draw product detections only if POS is active
    if pos_active:
        for item in detections:
            x1, y1, x2, y2 = item["bbox"]
            label = f"{item['name']} P{item['price']:.2f}"
            cv2.rectangle(annotated, (x1, y1), (x2, y2), (68, 214, 44), 2)
            
            # Background for text
            (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
            cv2.rectangle(annotated, (x1, y1 - th - 10), (x1 + tw, y1), (68, 214, 44), -1)
            cv2.putText(annotated, label, (x1, y1 - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    
    # Draw instruction hint
    hint = "Show OPEN HAND then FIST to toggle POS"
    cv2.putText(annotated, hint, (10, h - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
    
    return annotated


def generate_frames():
    """Generate annotated frames for video stream."""
    global last_product_detections, last_gesture_info, last_inference_time, pos_active, items_added_this_frame
    
    cam = get_camera()
    
    while True:
        success, frame = cam.read()
        if not success:
            logger.warning("Failed to read frame from camera")
            break
        
        # Always detect gestures
        gesture, triggered = detect_gesture_sequence(frame)
        
        # Detect products only if POS is active
        products = []
        inference_time = 0.0
        items_added_this_frame = []
        
        if pos_active:
            products, inference_time = detect_products(frame)
            
            # Add detected items to cart
            for product in products:
                if add_to_cart(product):
                    items_added_this_frame.append(product["name"])
                    

        
        # Update state
        last_product_detections = products
        items_added_prev = last_gesture_info.get("items_added", [])
        items_added_new = items_added_this_frame + items_added_prev
        last_gesture_info = {
            "gesture": gesture,
            "pos_active": pos_active,
            "triggered": triggered,
            "items_added": items_added_new,
        }
        last_inference_time = inference_time
        
        # Annotate frame
        annotated = annotate_frame(frame, products, gesture, pos_active)
        
        # Encode frame
        ret, buffer = cv2.imencode(".jpg", annotated, [cv2.IMWRITE_JPEG_QUALITY, 85])
        if not ret:
            continue
        
        frame_bytes = buffer.tobytes()
        yield (
            b"--frame\r\n"
            b"Content-Type: image/jpeg\r\n\r\n" + frame_bytes + b"\r\n"
        )


# ---------------------------------------------------------------------------
# API Endpoints
# ---------------------------------------------------------------------------
@app.get("/api/status")
async def get_status():
    """Get current POS status including gesture and detection info."""
    items_added_value = last_gesture_info.get("items_added", [])
    last_gesture_info["items_added"] = []
    return {
        "pos_active": pos_active,
        "gesture": last_gesture_info.get("gesture"),
        "items_added": items_added_value,
        "products": last_product_detections,
        "inference_time_ms": round(last_inference_time * 1000, 2),
        "cart": get_cart_summary(),
        "timestamp": datetime.now().isoformat(),
    }


@app.get("/api/cart")
async def get_cart():
    """Get current cart contents."""
    return get_cart_summary()


@app.post("/api/cart/clear")
async def api_clear_cart():
    """Clear the cart."""
    clear_cart()
    return {"status": "cleared", "cart": get_cart_summary()}


@app.get("/api/products")
async def list_products():
    """List all available products and prices."""
    products = []
    for class_name, info in PRODUCT_DATABASE.items():
        products.append({
            "class_name": class_name,
            "name": info["name"],
            "price": info["price"],
            "category": info["category"],
        })
    return {"products": products}


@app.get("/api/info")
async def get_info():
    """Get system information."""
    ensure_models()
    return {
        "server": "Gesture Controlled Kiosk POS",
        "camera_index": CONFIG["camera_index"],
        "resolution": f"{CONFIG['frame_width']}x{CONFIG['frame_height']}",
        "fps": CONFIG["frame_rate"],
        "product_model_loaded": product_model is not None,
        "mediapipe_available": MEDIAPIPE_AVAILABLE,
        "tts_available": TTS_AVAILABLE,
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    try:
        cam = get_camera()
        success, _ = cam.read()
        return {
            "status": "healthy" if success else "degraded",
            "camera_open": cam.isOpened(),
            "pos_active": pos_active,
            "mediapipe_ready": hands_detector is not None,
            "tts_ready": tts_engine is not None,
        }
    except Exception as e:
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)


@app.get("/video_feed")
async def video_feed():
    """MJPEG video stream endpoint."""
    return StreamingResponse(
        generate_frames(),
        media_type="multipart/x-mixed-replace; boundary=frame",
    )


@app.on_event("startup")
async def startup_event():
    """Initialize models and systems on startup."""
    init_mediapipe()
    init_tts()
    ensure_models()
    logger.info("Kiosk POS system started")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown."""
    global camera, hands_detector
    
    if camera is not None and camera.isOpened():
        camera.release()
        logger.info("Camera released")
    
    if hands_detector is not None:
        hands_detector.close()
        logger.info("MediaPipe Hands closed")


# ---------------------------------------------------------------------------
# Static Files
# ---------------------------------------------------------------------------
PUBLIC_DIR = BASE_DIR / "public"

if PUBLIC_DIR.exists():
    app.mount("/public", StaticFiles(directory=str(PUBLIC_DIR)), name="public")
    logger.info(f"Serving public assets from {PUBLIC_DIR}")

if WEB_DIR.exists():
    app.mount("/", StaticFiles(directory=str(WEB_DIR), html=True), name="static")
    logger.info(f"Serving web interface from {WEB_DIR}")
else:
    logger.warning(f"Web directory not found at {WEB_DIR}")
    
    @app.get("/")
    async def fallback_root():
        return HTMLResponse("""
        <html>
            <head><title>Kiosk POS</title></head>
            <body style="background:#111;color:#eee;font-family:Arial;text-align:center;padding-top:40px;">
                <h1>Kiosk POS Backend</h1>
                <p>Static interface is not available.</p>
            </body>
        </html>
        """)


# ---------------------------------------------------------------------------
# Main Entry Point
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
