from flask import Flask, render_template, Response, request, jsonify
import cv2
import os
import smtplib
from email.mime.text import MIMEText  # Fixed: MimeText -> MIMEText
from email.mime.multipart import MIMEMultipart

app = Flask(__name__)

# Global variables to control detection
detection_active = False
face_count = 0

# Initialize camera with multiple fallback options
def initialize_camera():
    # Try different camera indexes
    for i in range(3):
        camera = cv2.VideoCapture(i)
        if camera.isOpened():
            print(f"✅ Camera found at index {i}")
            # Set camera properties for better performance
            camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            camera.set(cv2.CAP_PROP_FPS, 30)
            return camera, True
    
    print("❌ No camera found. Using sample image mode.")
    return None, False

camera, camera_available = initialize_camera()

# Load face detection cascade
face_cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
if os.path.exists(face_cascade_path):
    face_cascade = cv2.CascadeClassifier(face_cascade_path)
    print("✅ Face cascade loaded successfully")
else:
    print("❌ Face cascade file not found")
    face_cascade = None

# Load sample image for fallback
sample_image = None
sample_image_path = 'screenshot_20251107_111701_2_faces.jpg'
if os.path.exists(sample_image_path):
    sample_image = cv2.imread(sample_image_path)
    print("✅ Sample image loaded for fallback")

def detect_faces(frame):
    """Detect faces in a frame with optimized parameters"""
    global face_count
    
    if face_cascade is None or not detection_active:
        face_count = 0
        return frame
    
    # Convert to grayscale and resize for faster processing
    small_frame = cv2.resize(frame, (320, 240))
    gray = cv2.cvtColor(small_frame, cv2.COLOR_BGR2GRAY)
    
    # Detect faces with optimized parameters for speed
    faces = face_cascade.detectMultiScale(
        gray,
        scaleFactor=1.1,
        minNeighbors=5,
        minSize=(50, 50),
        flags=cv2.CASCADE_SCALE_IMAGE
    )
    
    # Scale coordinates back to original size
    scale_x = frame.shape[1] / 320
    scale_y = frame.shape[0] / 240
    
    face_count = len(faces)
    for (x, y, w, h) in faces:
        x = int(x * scale_x)
        y = int(y * scale_y)
        w = int(w * scale_x)
        h = int(h * scale_y)
        
        # Draw rectangle around face
        cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
        cv2.putText(frame, f'Face', (x, y - 10), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
    
    return frame

def generate_frames():
    frame_count = 0
    while True:
        if camera_available and camera is not None:
            # Read from camera
            success, frame = camera.read()
            if not success:
                print("❌ Failed to read from camera")
                break
        else:
            # Use sample image if camera not available
            if sample_image is not None:
                frame = sample_image.copy()
                success = True
            else:
                success = False
        
        if success:
            frame_count += 1
            frame = detect_faces(frame)
            
            # Add status info to frame
            status_text = "DETECTION ACTIVE" if detection_active else "DETECTION INACTIVE"
            status_color = (0, 255, 0) if detection_active else (0, 0, 255)
            
            cv2.putText(frame, f'Faces: {face_count}', (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            cv2.putText(frame, status_text, (10, 60), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, status_color, 2)
            cv2.putText(frame, 'AI Face Detection System', (10, frame.shape[0] - 10), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            
            # Encode frame as JPEG
            ret, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 80])
            frame_bytes = buffer.tobytes()
            
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
        else:
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + b'\r\n')

# Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/detection')
def detection():
    return render_template('detection.html')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/contact')
def contact():
    return render_template('contact.html')

@app.route('/video_feed')
def video_feed():
    return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/start_detection')
def start_detection():
    global detection_active
    detection_active = True
    return {"status": "success", "message": "Face detection started"}

@app.route('/stop_detection')
def stop_detection():
    global detection_active
    detection_active = False
    return {"status": "success", "message": "Face detection stopped"}

@app.route('/submit_contact', methods=['POST'])
def submit_contact():
    try:
        data = request.json
        name = data.get('name')
        email = data.get('email')
        message = data.get('message')
        
        # Here you can add email sending logic
        print(f"Contact form submission: {name}, {email}, {message}")
        
        return jsonify({
            "status": "success", 
            "message": "Thank you for your message! We'll get back to you soon."
        })
    except Exception as e:
        return jsonify({
            "status": "error", 
            "message": "Failed to send message. Please try again."
        })

@app.route('/status')
def system_status():
    return {
        "camera_available": camera_available,
        "face_cascade_loaded": face_cascade is not None,
        "sample_image_available": sample_image is not None,
        "detection_active": detection_active,
        "current_face_count": face_count
    }

# Clean up function
def cleanup():
    if camera is not None:
        camera.release()
    cv2.destroyAllWindows()

if __name__ == '__main__':
    try:
        print("🚀 Starting AI Face Detection System...")
        print("📷 Camera Status:", "Connected" if camera_available else "Not Available - Using Sample Image")
        print("🌐 Server: http://localhost:5000")
        print("➡️  Open your browser and go to: http://localhost:5000")
        print("⏹️  Press Ctrl+C to stop the server")
        
        app.run(debug=True, host='0.0.0.0', port=5000)
    except KeyboardInterrupt:
        print("\n🛑 Shutting down server...")
    finally:
        cleanup()
        print("✅ Cleanup completed")