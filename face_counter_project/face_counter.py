import cv2
import numpy as np
from datetime import datetime
import time
import sys

class FaceCounter:
    def __init__(self):
        """
        Initialize the Face Counter with Haar Cascade classifier
        """
        print("🔧 Initializing Face Counter...")
        
        # Load pre-trained face detection classifier
        try:
            self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
            if self.face_cascade.empty():
                raise Exception("Could not load face detection model")
            print("✅ Face detection model loaded successfully!")
        except Exception as e:
            print(f"❌ Error loading face detection model: {e}")
            sys.exit(1)
        
        # Initialize webcam with different backends for compatibility
        self.cap = None
        for backend in [cv2.CAP_DSHOW, cv2.CAP_ANY]:  # Try different backends
            self.cap = cv2.VideoCapture(0, backend)
            if self.cap.isOpened():
                print(f"✅ Webcam opened with backend: {backend}")
                break
        
        if not self.cap or not self.cap.isOpened():
            print("❌ Could not open webcam. Please check:")
            print("   1. Webcam is connected")
            print("   2. No other app is using the webcam")
            print("   3. Webcam drivers are installed")
            sys.exit(1)
        
        # Set camera properties
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        self.cap.set(cv2.CAP_PROP_FPS, 30)
        
        # Performance metrics
        self.frame_count = 0
        self.start_time = time.time()
        self.face_count_history = []
        
        print("🎯 Controls: Press 'q' to quit | 's' to save screenshot | 'r' to reset metrics")
        print("=" * 60)
    
    def preprocess_frame(self, frame):
        """
        Preprocess frame for better face detection
        """
        # Convert to grayscale
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Apply histogram equalization to improve contrast
        gray = cv2.equalizeHist(gray)
        
        return gray
    
    def detect_faces(self, frame):
        """
        Detect faces in the frame and return coordinates
        """
        gray = self.preprocess_frame(frame)
        
        # Detect faces with optimized parameters
        faces = self.face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(30, 30),
            flags=cv2.CASCADE_SCALE_IMAGE
        )
        
        return faces
    
    def draw_detections(self, frame, faces, fps):
        """
        Draw bounding boxes and information on the frame
        """
        frame_height, frame_width = frame.shape[:2]
        display_frame = frame.copy()
        
        # Draw header with information
        cv2.rectangle(display_frame, (0, 0), (frame_width, 90), (0, 0, 0), -1)
        cv2.putText(display_frame, f"Faces Detected: {len(faces)}", (10, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        cv2.putText(display_frame, f"FPS: {fps:.1f}", (10, 60), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        cv2.putText(display_frame, f"Frame: {self.frame_count}", (200, 60), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        # Draw footer with controls
        cv2.rectangle(display_frame, (0, frame_height-30), (frame_width, frame_height), (0, 0, 0), -1)
        cv2.putText(display_frame, "Press 'q' to quit | 's' to save screenshot", 
                   (10, frame_height-10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        # Draw bounding boxes around detected faces
        for i, (x, y, w, h) in enumerate(faces):
            # Draw rectangle around face
            cv2.rectangle(display_frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
            
            # Draw face number
            cv2.putText(display_frame, f"Face {i+1}", (x, y-10), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
            
            # Draw confidence indicator
            cv2.circle(display_frame, (x + w//2, y + h//2), 5, (255, 0, 0), -1)
        
        return display_frame
    
    def save_screenshot(self, frame, faces_count):
        """
        Save a screenshot with timestamp
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"screenshot_{timestamp}_{faces_count}_faces.jpg"
        cv2.imwrite(filename, frame)
        print(f"📸 Screenshot saved: {filename}")
    
    def calculate_fps(self):
        """
        Calculate current FPS
        """
        self.frame_count += 1
        elapsed_time = time.time() - self.start_time
        return self.frame_count / elapsed_time if elapsed_time > 0 else 0
    
    def run(self):
        """
        Main loop for face detection and counting
        """
        print("🚀 Starting face detection...")
        print("👤 Look at the webcam! You should see green boxes around faces.")
        
        try:
            while True:
                # Read frame from webcam
                ret, frame = self.cap.read()
                if not ret:
                    print("❌ Failed to grab frame. Trying to reconnect...")
                    time.sleep(1)
                    continue
                
                # Flip frame horizontally for mirror effect
                frame = cv2.flip(frame, 1)
                
                # Detect faces
                faces = self.detect_faces(frame)
                
                # Calculate FPS
                fps = self.calculate_fps()
                
                # Update face count history
                self.face_count_history.append(len(faces))
                if len(self.face_count_history) > 100:
                    self.face_count_history.pop(0)
                
                # Draw detections on frame
                display_frame = self.draw_detections(frame, faces, fps)
                
                # Display the resulting frame
                cv2.imshow('Face Counter - OpenCV Project', display_frame)
                
                # Handle key presses
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    print("👋 Quitting application...")
                    break
                elif key == ord('s'):
                    self.save_screenshot(display_frame, len(faces))
                elif key == ord('r'):
                    self.frame_count = 0
                    self.start_time = time.time()
                    print("🔄 Performance metrics reset")
        
        except Exception as e:
            print(f"❌ Error during execution: {e}")
        
        finally:
            # Release resources
            if self.cap:
                self.cap.release()
            cv2.destroyAllWindows()
            self.generate_report()
    
    def generate_report(self):
        """
        Generate a simple performance report
        """
        print("\n📊 Performance Report:")
        print(f"Total frames processed: {self.frame_count}")
        if self.face_count_history:
            avg_faces = np.mean(self.face_count_history)
            max_faces = np.max(self.face_count_history)
            print(f"Average faces per frame: {avg_faces:.2f}")
            print(f"Maximum faces detected: {max_faces}")
        
        total_time = time.time() - self.start_time
        print(f"Total runtime: {total_time:.2f} seconds")
        print(f"Overall FPS: {self.frame_count/total_time:.2f}")
        print("✅ Face Counter session completed successfully!")

def main():
    """
    Main function to run the Face Counter
    """
    print("=" * 60)
    print("🤖 OpenCV Face Counter - Professional Project")
    print("=" * 60)
    print("📋 System Check:")
    print(f"Python version: {sys.version}")
    print(f"OpenCV version: {cv2.__version__}")
    print(f"NumPy version: {np.__version__}")
    print("=" * 60)
    
    try:
        face_counter = FaceCounter()
        face_counter.run()
    
    except KeyboardInterrupt:
        print("\n🛑 Program interrupted by user")
    
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        print("\n💡 Troubleshooting tips:")
        print("1. Restart VS Code and try again")
        print("2. Check if webcam is being used by another app")
        print("3. Try running as Administrator (Windows)")
        print("4. Update webcam drivers")

if __name__ == "__main__":
    main()