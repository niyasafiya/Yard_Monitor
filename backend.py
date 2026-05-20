import cv2
import easyocr
from datetime import datetime

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import conn, cursor


# FASTAPI APP
app = FastAPI()


# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# OCR READER
reader = easyocr.Reader(['en'], gpu=False)


# HOME ROUTE
@app.get("/")
def home():

    return {
        "message": "Yard Monitor API Running"
    }


# GET LAST EVENTS
@app.get("/api/events")
def get_events():

    cursor.execute("""
    SELECT * FROM events
    ORDER BY timestamp DESC
    LIMIT 50
    """)

    rows = cursor.fetchall()

    data = []

    for row in rows:

        data.append({
            "id": row[0],
            "plate": row[1],
            "direction": row[2],
            "authorized": row[3],
            "timestamp": row[4]
        })

    return data


# CURRENT YARD STATUS
@app.get("/api/yard-status")
def yard_status():

    cursor.execute("""
    SELECT * FROM yard_status
    WHERE still_inside = 1
    """)

    rows = cursor.fetchall()

    data = []

    for row in rows:

        data.append({
            "plate": row[0],
            "entered_at": row[1],
            "still_inside": row[2]
        })

    return data


# DETECT PLATE
@app.post("/api/detect")
def detect_plate():

    try:

        # OPEN CAMERA
        cap = cv2.VideoCapture(0)

        ret, frame = cap.read()
        # CREATE UNIQUE IMAGE NAME
        timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S"
        )

        image_path = f"photos/{timestamp}.jpg"

# SAVE IMAGE
        cv2.imwrite(image_path, frame)

        cap.release()

        if not ret:

            return {
                "plate": "CAMERA ERROR",
                "authorized": False
            }

        # CONVERT TO GRAYSCALE
        gray = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2GRAY
        )

        # REMOVE NOISE
        gray = cv2.bilateralFilter(
            gray,
            11,
            17,
            17
        )

        # THRESHOLD
        gray = cv2.threshold(
            gray,
            150,
            255,
            cv2.THRESH_BINARY
        )[1]

        # OCR
        results = reader.readtext(
            gray,
            allowlist='ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789',
            paragraph=False
        )

        detected_plate = "UNKNOWN"

        best_confidence = 0

        # FIND BEST RESULT
        for (bbox, text, confidence) in results:

            text = text.replace(" ", "")

            if confidence > best_confidence:

                detected_plate = text
                best_confidence = confidence

        # DATABASE CHECK
        cursor.execute(
            "SELECT * FROM vehicles WHERE plate_number = ?",
            (detected_plate,)
        )

        result = cursor.fetchone()

        authorized = result is not None

        # SAVE EVENT
        cursor.execute("""
        INSERT INTO events
        (plate, direction, authorized)

        VALUES (?, ?, ?)
        """, (
            detected_plate,
            "IN",
            authorized
        ))

        conn.commit()

        return {
            "plate": detected_plate,
            "authorized": authorized,
            "confidence": f"{best_confidence:.0%}"
        }

    except Exception as e:

        print(e)

        return {
            "plate": "ERROR",
            "authorized": False
        }