import cv2
import numpy as np
from pathlib import Path
from typing import Optional, Tuple, List
import mediapipe as mp

class FaceDetector:
    def __init__(self):
        self.mp_face_detection = mp.solutions.face_detection
        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_detection = self.mp_face_detection.FaceDetection(
            model_selection=0, min_detection_confidence=0.5
        )
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            static_image_mode=True,
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
    
    def detect_face(self, image_path: str) -> Optional[dict]:
        """
        Detect face in image and return face information
        
        Returns:
            dict: Contains face bounding box, landmarks, and confidence
        """
        try:
            # Read image
            image = cv2.imread(image_path)
            if image is None:
                raise ValueError(f"Could not read image: {image_path}")
            
            # Convert RGB (MediaPipe expects RGB)
            image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            height, width = image_rgb.shape[:2]
            
            # Detect faces
            results = self.face_detection.process(image_rgb)
            
            if not results.detections:
                return None
            
            # Get the first detected face
            detection = results.detections[0]
            
            # Get bounding box
            bbox = detection.location_data.relative_bounding_box
            x = int(bbox.xmin * width)
            y = int(bbox.ymin * height)
            w = int(bbox.width * width)
            h = int(bbox.height * height)
            
            # Ensure bounding box is within image bounds
            x = max(0, x)
            y = max(0, y)
            w = min(width - x, w)
            h = min(height - y, h)
            
            # Get face landmarks for better alignment
            mesh_results = self.face_mesh.process(image_rgb)
            landmarks = None
            
            if mesh_results.multi_face_landmarks:
                face_landmarks = mesh_results.multi_face_landmarks[0]
                landmarks = []
                for landmark in face_landmarks.landmark:
                    landmarks.append({
                        'x': landmark.x * width,
                        'y': landmark.y * height,
                        'z': landmark.z
                    })
            
            return {
                'bbox': (x, y, w, h),
                'confidence': detection.score[0],
                'landmarks': landmarks,
                'image_size': (width, height)
            }
            
        except Exception as e:
            print(f"Error detecting face: {str(e)}")
            return None
    
    def extract_face_region(self, image_path: str, padding: float = 0.2) -> Optional[np.ndarray]:
        """
        Extract face region with padding
        """
        face_info = self.detect_face(image_path)
        if not face_info:
            return None
        
        image = cv2.imread(image_path)
        x, y, w, h = face_info['bbox']
        
        # Add padding
        pad_x = int(w * padding)
        pad_y = int(h * padding)
        
        x = max(0, x - pad_x)
        y = max(0, y - pad_y)
        w = min(image.shape[1] - x, w + 2 * pad_x)
        h = min(image.shape[0] - y, h + 2 * pad_y)
        
        face_region = image[y:y+h, x:x+w]
        return face_region
    
    def get_facial_landmarks_points(self, image_path: str) -> Optional[List[Tuple[int, int]]]:
        """
        Get specific facial landmark points for alignment
        """
        face_info = self.detect_face(image_path)
        if not face_info or not face_info['landmarks']:
            return None
        
        # Key landmark indices for face alignment
        # These correspond to important facial features
        key_landmarks = [
            # Eyes
            33, 133,  # Left eye corners
            362, 263,  # Right eye corners
            # Nose
            1,  # Nose tip
            # Mouth
            13, 14,  # Mouth corners
            # Face outline
            10, 151,  # Top and bottom of face
            172, 397,  # Side face points
        ]
        
        landmarks = face_info['landmarks']
        key_points = []
        
        for idx in key_landmarks:
            if idx < len(landmarks):
                point = landmarks[idx]
                key_points.append((int(point['x']), int(point['y'])))
        
        return key_points if len(key_points) >= 5 else None
    
    def validate_face_quality(self, image_path: str) -> dict:
        """
        Validate face quality for swapping
        """
        face_info = self.detect_face(image_path)
        if not face_info:
            return {'valid': False, 'reason': 'No face detected'}
        
        confidence = face_info['confidence']
        x, y, w, h = face_info['bbox']
        
        # Check confidence
        if confidence < 0.5:
            return {'valid': False, 'reason': 'Low confidence detection'}
        
        # Check face size (should be reasonable size)
        face_area = w * h
        image_area = face_info['image_size'][0] * face_info['image_size'][1]
        face_ratio = face_area / image_area
        
        if face_ratio < 0.02:  # Face too small
            return {'valid': False, 'reason': 'Face too small'}
        if face_ratio > 0.8:  # Face too large (too close)
            return {'valid': False, 'reason': 'Face too large'}
        
        # Check aspect ratio
        aspect_ratio = h / w
        if aspect_ratio < 0.8 or aspect_ratio > 1.5:
            return {'valid': False, 'reason': 'Unusual face aspect ratio'}
        
        return {
            'valid': True,
            'confidence': confidence,
            'face_size': (w, h),
            'face_ratio': face_ratio,
            'aspect_ratio': aspect_ratio
        }
    
    def __del__(self):
        """Cleanup MediaPipe resources"""
        if hasattr(self, 'face_detection'):
            self.face_detection.close()
        if hasattr(self, 'face_mesh'):
            self.face_mesh.close()
