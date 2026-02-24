import cv2
from pyzbar import pyzbar
from typing import Optional

class ScannerService:
    """Service to handle webcam barcode scanning."""
    
    def __init__(self, camera_index: int = 0):
        # camera_index 0 is usually the default built-in webcam. 
        # Change to 1 or 2 if you have multiple cameras.
        self.camera_index = camera_index

    def scan_barcode(self) -> Optional[str]:
        """
        Opens the webcam, looks for a barcode, and returns the decoded string.
        Press 'q' to cancel the scan manually.
        """
        cap = cv2.VideoCapture(self.camera_index)
        
        if not cap.isOpened():
            print("Error: Could not open webcam.")
            return None

        print("Webcam initialized. Hold a barcode up to the camera...")
        print("Press 'q' in the video window to cancel.")
        
        scanned_barcode = None

        while True:
            # Read a frame from the webcam
            ret, frame = cap.read()
            if not ret:
                print("Error: Failed to grab frame.")
                break

            # Decode any barcodes found in the current frame
            barcodes = pyzbar.decode(frame)

            for barcode in barcodes:
                # Extract the bounding box coordinates to draw a visual indicator
                (x, y, w, h) = barcode.rect
                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)

                # Decode the barcode data (comes as bytes, needs to be string)
                barcode_data = barcode.data.decode("utf-8")
                barcode_type = barcode.type

                # Print the data to the console
                print(f"Detected {barcode_type}: {barcode_data}")
                
                # Draw the text on the screen briefly
                text = f"{barcode_data} ({barcode_type})"
                cv2.putText(frame, text, (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
                
                scanned_barcode = barcode_data
                break # Exit the for-loop once we successfully capture one

            # Display the live video feed
            cv2.imshow("Barcode Scanner - Press 'q' to cancel", frame)

            # If we found a barcode, break the while-loop to return it
            if scanned_barcode:
                # Optional: pause for 500ms so the user sees the green success box
                cv2.waitKey(500) 
                break

            # Listen for the 'q' key to quit manually
            if cv2.waitKey(1) & 0xFF == ord('q'):
                print("Scan cancelled by user.")
                break

        # Clean up the camera resources and close the window
        cap.release()
        cv2.destroyAllWindows()

        return scanned_barcode

# --- Independent Test Block ---
if __name__ == "__main__":
    scanner = ScannerService()
    result = scanner.scan_barcode()
    
    if result:
        print(f"\n✅ Test Successful! Returned Barcode: {result}")
    else:
        print("\n❌ Test finished. No barcode was scanned.")