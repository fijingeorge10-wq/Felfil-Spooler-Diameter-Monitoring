### Project Overview

This project explores a camera-based approach to monitoring filament diameter during extrusion using the Felfil Spooler+.

The goal is to acquire the diameter measurements displayed on the machine's LCD, convert them into numerical data, visualize the measurements against time, and export the results to CSV for further analysis.

The approach does not require modification of the Arduino firmware.

### Project Demonstration

This video demonstrates the camera-based filament diameter monitoring system developed for the Felfil Spooler+.

The system uses OpenCV and Tesseract OCR to extract numerical diameter measurements from the LCD display. The recognized values are used to generate a live diameter-versus-time graph and record timestamped measurements in CSV format.

https://github.com/user-attachments/assets/1ceaec95-a8b7-411c-8e59-424c76c075cb





**Target filament diameter:** 1.75 mm

**Camera options:** Android IP camera or USB webcam.

**Technologies Used:**

Python

OpenCV — Video capture and image preprocessing

Tesseract OCR — Numerical character recognition

Matplotlib — Live diameter visualization

CSV — Measurement data recording

Android IP Webcam or USB webcam — Image acquisition

### Working Principle

A camera continuously captures the Felfil Spooler+ LCD.

OpenCV retrieves video frames and isolates the measured diameter region.

Image preprocessing improves digit readability.

Tesseract OCR recognizes the displayed diameter.

The program validates the recognized numerical value.

Accepted measurements are timestamped, plotted, and exported to CSV.

Installation

Install Python 3 and Tesseract OCR.

Install the required Python packages:

py -m pip install opencv-python matplotlib pytesseract numpy

Running the Program

For Android IP Webcam:

py felfil_live_diameter.py

For USB webcam:

py felfil_live_diameter_usb_webcam.py

Select the region containing the actual measured diameter when the camera preview opens.

### Measurement Configuration

Nominal filament diameter: 1.75 mm

OCR sampling interval: approximately 1 second

Accepted numerical range: 1.0–2.5 mm

Output: live graph and timestamped CSV measurements

### Current Limitations

Recognition accuracy depends on camera focus, lighting and LCD visibility.

OCR errors may occasionally produce incorrect measurements.

The system samples selected video frames rather than processing every frame.

Further validation against the displayed measurements is required.
