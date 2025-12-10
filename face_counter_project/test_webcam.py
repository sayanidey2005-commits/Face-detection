import cv2
import sys

print("Testing webcam...")
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("ERROR: Webcam not accessible!")
    print("Please check:")
    print("1. Webcam is connected")
    print("2. Close Zoom, Skype, Teams")
    print("3. Grant camera permissions")
    sys.exit(1)

print("SUCCESS: Webcam accessible!")
ret, frame = cap.read()

if ret:
    print("SUCCESS: Frame captured successfully!")
    cv2.imshow('Test - Press any key to close', frame)
    cv2.waitKey(0)
    cv2.destroyAllWindows()
else:
    print("ERROR: Could not capture frame")

cap.release()
print("Test completed!")