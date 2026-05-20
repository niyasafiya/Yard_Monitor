import cv2
import easyocr

reader = easyocr.Reader(['en'], gpu=False)

cap = cv2.VideoCapture(0)

cap.set(3, 1920)
cap.set(4, 1080)

while True:
    ret, frame = cap.read()

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    gray = cv2.GaussianBlur(gray, (3,3), 0)

    _, thresh = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY)

    h, w = thresh.shape

    plate = thresh[h//3:h//2, w//4:3*w//4]

    results = reader.readtext(
        plate,
        allowlist='ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'
    )

    for (bbox, text, confidence) in results:

        if confidence > 0.70:

            print(f"Plate detected: {text} — confidence: {confidence:.0%}")

    cv2.imshow("Plate Area", plate)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()