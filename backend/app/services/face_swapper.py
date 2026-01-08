import cv2
import numpy as np
from pathlib import Path
from typing import Optional, Tuple
import uuid

class FaceSwapper:
    def __init__(self):
        """Initialize face swapper with models"""
        self.face_mask = None
        self._initialize_masks()
    
    def _initialize_masks(self):
        """Create face mask for blending"""
        # Create a generic face-shaped mask
        mask_size = (512, 512)
        self.face_mask = np.zeros(mask_size, dtype=np.uint8)
        
        # Create elliptical face mask
        center = (mask_size[1] // 2, mask_size[0] // 2)
        axes = (180, 220)  # Width, height of ellipse
        cv2.ellipse(self.face_mask, center, axes, 0, 0, 360, 255, -1)
        
        # Add some refinement for better face shape
        # Remove areas for neck and forehead
        cv2.ellipse(self.face_mask, (center[0], center[1] + 100), (150, 80), 0, 0, 360, 0, -1)
        
        # Smooth the mask
        self.face_mask = cv2.GaussianBlur(self.face_mask, (15, 15), 0)
    
    def swap_faces(
        self,
        selfie_path: str,
        product_path: str,
        selfie_face_info: dict,
        product_face_info: dict,
        preserve_lighting: bool = True,
        preserve_pose: bool = True
    ) -> Path:
        """
        Perform face swapping from selfie to product image
        """
        try:
            # Load images
            selfie_img = cv2.imread(selfie_path)
            product_img = cv2.imread(product_path)
            
            if selfie_img is None or product_img is None:
                raise ValueError("Could not load images")
            
            # Extract face regions
            selfie_face = self._extract_face_region(selfie_img, selfie_face_info['bbox'])
            product_face = self._extract_face_region(product_img, product_face_info['bbox'])
            
            if selfie_face is None or product_face is None:
                raise ValueError("Could not extract face regions")
            
            # Align faces
            aligned_selfie = self._align_faces(selfie_face, product_face, selfie_face_info, product_face_info)
            
            # Match lighting if requested
            if preserve_lighting:
                aligned_selfie = self._match_lighting(aligned_selfie, product_face)
            
            # Adjust colors to match skin tone
            aligned_selfie = self._adjust_skin_tone(aligned_selfie, product_face)
            
            # Create mask for blending
            mask = self._create_blend_mask(aligned_selfie.shape[:2])
            
            # Blend faces
            result_face = self._blend_faces(aligned_selfie, product_face, mask)
            
            # Place swapped face back into product image
            final_image = self._place_face_in_image(
                result_face, 
                product_img, 
                product_face_info['bbox']
            )
            
            # Save result
            result_id = str(uuid.uuid4())
            result_path = Path("uploads") / f"result_{result_id}.jpg"
            cv2.imwrite(str(result_path), final_image)
            
            return result_path
            
        except Exception as e:
            print(f"Error in face swap: {str(e)}")
            raise e
    
    def _extract_face_region(self, image: np.ndarray, bbox: Tuple[int, int, int, int]) -> np.ndarray:
        """Extract face region from image"""
        x, y, w, h = bbox
        
        # Add some padding
        padding = 20
        x = max(0, x - padding)
        y = max(0, y - padding)
        w = min(image.shape[1] - x, w + 2 * padding)
        h = min(image.shape[0] - y, h + 2 * padding)
        
        return image[y:y+h, x:x+w]
    
    def _align_faces(
        self, 
        selfie_face: np.ndarray, 
        product_face: np.ndarray,
        selfie_info: dict,
        product_info: dict
    ) -> np.ndarray:
        """
        Align selfie face to match product face pose
        """
        # Resize selfie to match product face dimensions
        aligned_selfie = cv2.resize(selfie_face, (product_face.shape[1], product_face.shape[0]))
        
        # If landmarks are available, use them for better alignment
        if (selfie_info.get('landmarks') and product_info.get('landmarks')):
            aligned_selfie = self._landmark_based_alignment(
                aligned_selfie, product_face, selfie_info, product_info
            )
        
        return aligned_selfie
    
    def _landmark_based_alignment(
        self,
        selfie_face: np.ndarray,
        product_face: np.ndarray,
        selfie_info: dict,
        product_info: dict
    ) -> np.ndarray:
        """
        Align faces using facial landmarks for more accurate pose matching
        """
        # Extract key points for alignment (eyes, nose, mouth)
        selfie_points = self._get_alignment_points(selfie_info['landmarks'])
        product_points = self._get_alignment_points(product_info['landmarks'])
        
        if len(selfie_points) >= 3 and len(product_points) >= 3:
            # Calculate transformation matrix
            selfie_pts = np.float32(selfie_points)
            product_pts = np.float32(product_points)
            
            # Find similarity transformation
            matrix = cv2.estimateAffinePartial2D(selfie_pts, product_pts)[0]
            
            if matrix is not None:
                # Apply transformation
                aligned = cv2.warpAffine(selfie_face, matrix, (product_face.shape[1], product_face.shape[0]))
                return aligned
        
        # Fallback to simple resize if landmark alignment fails
        return cv2.resize(selfie_face, (product_face.shape[1], product_face.shape[0]))
    
    def _get_alignment_points(self, landmarks: list) -> list:
        """Extract key points for face alignment"""
        if not landmarks:
            return []
        
        # Use eye corners and nose tip for alignment
        key_indices = [33, 133, 362, 263, 1]  # Left eye, right eye, nose
        points = []
        
        for idx in key_indices:
            if idx < len(landmarks):
                point = landmarks[idx]
                points.append([point['x'], point['y']])
        
        return points
    
    def _match_lighting(self, source_face: np.ndarray, target_face: np.ndarray) -> np.ndarray:
        """
        Match lighting conditions between faces
        """
        # Convert to LAB color space for better lighting adjustment
        source_lab = cv2.cvtColor(source_face, cv2.COLOR_BGR2LAB)
        target_lab = cv2.cvtColor(target_face, cv2.COLOR_BGR2LAB)
        
        # Match mean and standard deviation of L channel (lightness)
        source_l = source_lab[:, :, 0].astype(np.float32)
        target_l = target_lab[:, :, 0].astype(np.float32)
        
        source_mean, source_std = cv2.meanStdDev(source_l)
        target_mean, target_std = cv2.meanStdDev(target_l)
        
        # Normalize and adjust
        source_l_norm = (source_l - source_mean[0]) / source_std[0]
        adjusted_l = source_l_norm * target_std[0] + target_mean[0]
        
        # Clip values to valid range
        adjusted_l = np.clip(adjusted_l, 0, 255).astype(np.uint8)
        
        # Combine back
        result_lab = source_lab.copy()
        result_lab[:, :, 0] = adjusted_l
        
        # Convert back to BGR
        result = cv2.cvtColor(result_lab, cv2.COLOR_LAB2BGR)
        return result
    
    def _adjust_skin_tone(self, source_face: np.ndarray, target_face: np.ndarray) -> np.ndarray:
        """
        Adjust skin tone to match target face better
        """
        # Simple color transfer using mean and std in RGB space
        source_float = source_face.astype(np.float32) / 255.0
        target_float = target_face.astype(np.float32) / 255.0
        
        result = source_float.copy()
        
        for i in range(3):  # For each channel
            source_mean = np.mean(source_float[:, :, i])
            source_std = np.std(source_float[:, :, i])
            target_mean = np.mean(target_float[:, :, i])
            target_std = np.std(target_float[:, :, i])
            
            # Apply color transfer
            if source_std > 0:
                result[:, :, i] = (source_float[:, :, i] - source_mean) / source_std * target_std + target_mean
        
        # Clip and convert back
        result = np.clip(result * 255, 0, 255).astype(np.uint8)
        return result
    
    def _create_blend_mask(self, shape: Tuple[int, int]) -> np.ndarray:
        """Create blending mask for seamless integration"""
        h, w = shape
        
        # Resize face mask to current face size
        mask = cv2.resize(self.face_mask, (w, h))
        
        # Create gradient mask for better blending
        mask = mask.astype(np.float32) / 255.0
        
        # Apply Gaussian blur for smooth edges
        mask = cv2.GaussianBlur(mask, (21, 21), 0)
        
        return mask
    
    def _blend_faces(
        self, 
        source_face: np.ndarray, 
        target_face: np.ndarray, 
        mask: np.ndarray
    ) -> np.ndarray:
        """
        Blend source face into target face using mask
        """
        # Convert mask to 3 channels
        mask_3d = np.stack([mask] * 3, axis=-1)
        
        # Blend using alpha blending
        result = source_face * mask_3d + target_face * (1 - mask_3d)
        
        return result.astype(np.uint8)
    
    def _place_face_in_image(
        self, 
        swapped_face: np.ndarray, 
        product_image: np.ndarray, 
        bbox: Tuple[int, int, int, int]
    ) -> np.ndarray:
        """
        Place the swapped face back into the product image
        """
        x, y, w, h = bbox
        
        # Ensure the face fits within bounds
        face_h, face_w = swapped_face.shape[:2]
        
        # Adjust coordinates if needed
        start_x = max(0, x)
        start_y = max(0, y)
        end_x = min(product_image.shape[1], x + face_w)
        end_y = min(product_image.shape[0], y + face_h)
        
        # Crop face if necessary
        face_crop_x = start_x - x
        face_crop_y = start_y - y
        face_end_x = face_crop_x + (end_x - start_x)
        face_end_y = face_crop_y + (end_y - start_y)
        
        cropped_face = swapped_face[face_crop_y:face_end_y, face_crop_x:face_end_x]
        
        # Create result image
        result = product_image.copy()
        
        # Create mask for this specific placement
        mask = np.ones((cropped_face.shape[0], cropped_face.shape[1]), dtype=np.float32)
        mask = cv2.GaussianBlur(mask, (15, 15), 0)
        mask_3d = np.stack([mask] * 3, axis=-1)
        
        # Blend the face into the image
        result[start_y:end_y, start_x:end_x] = (
            cropped_face * mask_3d + 
            result[start_y:end_y, start_x:end_x] * (1 - mask_3d)
        ).astype(np.uint8)
        
        return result
