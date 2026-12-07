"""Felfil LCD optical diameter logger. Does not connect to the Arduino.

Windows 11: py -m pip install opencv-python matplotlib pytesseract numpy
Also install Tesseract OCR for Windows (UB Mannheim distribution).
USB webcam: connect to Windows 11; no phone or Wi-Fi required.
"""
import csv
import re
import time
from collections import deque
from datetime import datetime
from pathlib import Path

import cv2
import matplotlib.pyplot as plt
import pytesseract

TESSERACT = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
if Path(TESSERACT).is_file():
    pytesseract.pytesseract.tesseract_cmd = TESSERACT

TARGET_MM = 1.75
SAMPLE_INTERVAL_SECONDS = 1.0
# Loose plausible bounds are not an assurance of accuracy. Verify on the LCD.
MIN_MM, MAX_MM = 1.0, 2.5


def extract_diameter(image):
    """Try several preprocessing variants, then accept a plausible x.xx reading."""
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    enlarged = cv2.resize(gray, None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC)
    enlarged = cv2.GaussianBlur(enlarged, (3, 3), 0)
    _, binary = cv2.threshold(enlarged, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    variants = [binary, cv2.bitwise_not(binary), enlarged]
    config = "--psm 7 -c tessedit_char_whitelist=0123456789.,"
    for candidate in variants:
        text = pytesseract.image_to_string(candidate, config=config).strip().replace(",", ".")
        for match in re.finditer(r"(?<!\d)(\d\.\d{1,3})(?!\d)", text):
            value = float(match.group(1))
            if MIN_MM <= value <= MAX_MM:
                return value, text, candidate
    return None, "", binary


def main():
    print("Felfil Spooler+ camera diameter logger")
    print("Keep the machine powered normally; do not connect its Arduino via USB.")
    # Select a USB webcam. Index 0 is usually the first camera, 1 the second.
    raw_index = input("Camera number [0, or 1 for another camera]: ").strip()
    try:
        camera_index = int(raw_index) if raw_index else 0
    except ValueError:
        print("Camera number must be a whole number, such as 0 or 1.")
        return
    print("Connecting to webcam", camera_index)
    camera = cv2.VideoCapture(camera_index, cv2.CAP_DSHOW)
    if not camera.isOpened():
        print("Cannot open webcam. Close the Windows Camera app and try camera number 1 or 0.")
        camera.release()
        return
    ok, frame = camera.read()
    if not ok:
        print("Could not receive video. Check the USB cable, camera permissions and camera index.")
        camera.release()
        return
    print("Draw a tight rectangle around the *measured diameter number only*, not a target/setpoint or speed.")
    print("Press ENTER/SPACE to confirm your selection, or C to redo it.")
    x, y, w, h = map(int, cv2.selectROI("Select measured diameter number", frame, showCrosshair=True, fromCenter=False))
    cv2.destroyWindow("Select measured diameter number")
    if w < 5 or h < 5:
        print("No useful area selected. Exiting.")
        camera.release()
        return
    try:
        pytesseract.get_tesseract_version()
    except Exception as e:
        print("Tesseract OCR not found. Install it and check the location at the top of this script.", e)
        camera.release()
        return

    output = Path.cwd() / ("felfil_diameter_" + datetime.now().strftime("%Y%m%d_%H%M%S") + ".csv")
    print("Saving accepted readings to:", output)
    print("Press Q in the camera preview to quit. The graph updates live.")
    plt.ion()
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.set_title("Felfil Spooler+ — optically read filament diameter")
    ax.set_xlabel("Elapsed time (seconds)")
    ax.set_ylabel("Measured diameter (mm)")
    ax.axhline(TARGET_MM, color="tab:red", linestyle="--", label="Target 1.75 mm")
    line, = ax.plot([], [], color="tab:blue", label="Camera OCR reading")
    ax.legend(loc="upper right")
    ax.grid(True, alpha=0.3)
    xs, ys = deque(maxlen=600), deque(maxlen=600)
    start = time.monotonic()
    last_ocr = 0.0
    last_read = "Waiting for first reading..."
    with output.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["timestamp_local", "elapsed_seconds", "diameter_mm", "target_mm"])
        try:
            while plt.fignum_exists(fig.number):
                ok, frame = camera.read()
                if not ok:
                    print("Camera stream ended. Check webcam USB connection.")
                    break
                now = time.monotonic()
                if now - last_ocr >= SAMPLE_INTERVAL_SECONDS:
                    last_ocr = now
                    roi = frame[y:y + h, x:x + w]
                    if roi.size:
                        try:
                            value, raw_text, _ = extract_diameter(roi)
                        except pytesseract.TesseractError as e:
                            print("OCR failed:", e)
                            break
                        if value is not None:
                            sec = round(now - start, 2)
                            xs.append(sec)
                            ys.append(value)
                            writer.writerow([datetime.now().isoformat(timespec="seconds"), sec, value, TARGET_MM])
                            f.flush()
                            last_read = f"Measured: {value:.3f} mm"
                            print(f"{sec:7.1f}s    {value:.3f} mm")
                            line.set_data(list(xs), list(ys))
                            ax.set_xlim(max(0, sec - 120), max(30, sec + 2))
                            low, high = min(ys), max(ys)
                            ax.set_ylim(min(1.60, low - 0.05), max(1.90, high + 0.05))
                            fig.canvas.draw_idle()
                        else:
                            last_read = "No valid diameter detected; adjust camera / ROI"
                shown = frame.copy()
                cv2.rectangle(shown, (x, y), (x+w, y+h), (0, 255, 0), 2)
                cv2.putText(shown, last_read, (15, max(30, y - 15)), cv2.FONT_HERSHEY_SIMPLEX,
                            0.7, (0, 255, 0), 2)
                cv2.imshow("Felfil LCD camera - press Q to exit", shown)
                if cv2.waitKey(1) & 0xFF in (ord("q"), ord("Q"), 27):
                    break
                plt.pause(0.001)
        except KeyboardInterrupt:
            pass
    camera.release()
    cv2.destroyAllWindows()
    plt.close("all")
    print("Finished. CSV saved at:", output)
    print("IMPORTANT: OCR readings can be wrong. Check against the LCD before using for quality decisions.")


if __name__ == "__main__":
    main()
