import cv2
import numpy as np


def calculate_face_sweater_ratio(image_path, face_cascade_path):
    """
    Calculates an approximate ratio of face area to sweater area in an image.

    :param image_path: Path to the input image
    :param face_cascade_path: Path to Haar Cascade XML file for face detection
    :return: ratio (face_area / sweater_area) or None if detection fails
    """
    # Load image
    img = cv2.imread(image_path)
    if img is None:
        print("Failed to load image.")
        return None

    # Convert to grayscale for face detection
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # Load the Haar Cascade for face detection
    face_cascade = cv2.CascadeClassifier(face_cascade_path)

    # Detect faces
    faces = face_cascade.detectMultiScale(gray, 1.3, 5)

    if len(faces) == 0:
        print("No face found.")
        return None

    # Assume the first detected face is the person in the image
    (x, y, w, h) = faces[0]
    face_area = w * h

    # ---- Simple approach for "sweater" area estimation ----
    # We can approximate the sweater region by using color thresholding.
    # This example shows a (very rough) threshold for red color,
    # because the sweater in the sample image is red.
    # You will need to adjust the lower and upper boundaries to match the sweater color.

    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

    # Lower boundary for red color in HSV (adjust as needed)
    lower_red = np.array([0, 70, 50])
    upper_red = np.array([10, 255, 255])
    mask1 = cv2.inRange(hsv, lower_red, upper_red)

    # Upper boundary for red color in HSV (covering upper hue range)
    lower_red2 = np.array([170, 70, 50])
    upper_red2 = np.array([180, 255, 255])
    mask2 = cv2.inRange(hsv, lower_red2, upper_red2)

    # Combine the two masks
    sweater_mask = mask1 + mask2

    # Perform morphological operations to remove noise
    kernel = np.ones((5, 5), np.uint8)
    sweater_mask = cv2.morphologyEx(sweater_mask, cv2.MORPH_OPEN, kernel)
    sweater_mask = cv2.morphologyEx(sweater_mask, cv2.MORPH_CLOSE, kernel)

    # Calculate the number of sweater pixels
    sweater_area = cv2.countNonZero(sweater_mask)

    # If the sweater area is very small, detection might be off
    if sweater_area == 0:
        print("No sweater-like region found (check color thresholds).")
        return None

    ratio = face_area / float(sweater_area)

    print(f"Face area: {face_area}, Sweater area: {sweater_area}, Ratio: {ratio:.4f}")
    return ratio


if __name__ == "__main__":
    # Example usage:
    # 1) Provide the path to your image
    # 2) Provide the path to your Haar Cascade XML file (e.g., "haarcascade_frontalface_default.xml")

    image_path = "path_to_image.jpg"
    face_cascade_path = "haarcascade_frontalface_default.xml"

    face_to_sweater_ratio = calculate_face_sweater_ratio(image_path, face_cascade_path)
    print("Calculated Face-to-Sweater Ratio:", face_to_sweater_ratio)

