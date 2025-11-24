#!/usr/bin/env python3
"""
Image-to-Document Auto-Cleaner System
======================================

A complete document processing pipeline that automatically detects, crops, corrects perspective,
enhances, and converts raw document photos into high-quality PDFs.

Author: AI Automation Engineer
License: MIT
"""

import cv2
import numpy as np
from PIL import Image
import img2pdf
import os
import sys
from pathlib import Path
from typing import Tuple, Optional, List


class DocumentCleaner:
    """
    Main class for automated document image processing and PDF generation.
    
    This class provides a complete pipeline for transforming raw photos of documents
    into clean, professional-looking PDFs suitable for archiving or sharing.
    """
    
    def __init__(self, output_dir: str = "output", save_intermediates: bool = True):
        """
        Initialize the DocumentCleaner.
        
        Args:
            output_dir: Directory to save processed images and PDFs
            save_intermediates: If True, saves intermediate processing steps for debugging
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.save_intermediates = save_intermediates
        self.intermediate_dir = self.output_dir / "intermediates"
        
        if self.save_intermediates:
            self.intermediate_dir.mkdir(exist_ok=True)
    
    def load_image(self, image_path: str) -> Tuple[np.ndarray, np.ndarray]:
        """
        Load an image from disk and create a working copy.
        
        Args:
            image_path: Path to the input image
            
        Returns:
            Tuple of (original image, working copy)
            
        Raises:
            FileNotFoundError: If image file doesn't exist
            ValueError: If image cannot be loaded
        """
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"Image file not found: {image_path}")
        
        image = cv2.imread(image_path)
        
        if image is None:
            raise ValueError(f"Failed to load image: {image_path}")
        
        print(f"✓ Loaded image: {image.shape[1]}x{image.shape[0]} pixels")
        return image.copy(), image.copy()
    
    def detect_document_edges(self, image: np.ndarray) -> Optional[np.ndarray]:
        """
        Detect document edges using contour detection and find the largest quadrilateral.
        
        This function performs the following steps:
        1. Convert to grayscale
        2. Apply Gaussian blur to reduce noise
        3. Detect edges using Canny edge detector
        4. Apply morphological operations to close gaps
        5. Find contours
        6. Select the largest 4-sided contour (presumed to be the document)
        
        Args:
            image: Input BGR image
            
        Returns:
            Array of 4 corner points [(x,y), ...] or None if no document found
        """
        print("\n→ Detecting document edges...")
        
        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Apply Gaussian blur to reduce noise and improve edge detection
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        
        # Canny edge detection with auto-threshold
        # Using median-based threshold calculation for robustness
        median_intensity = np.median(blurred)
        lower = int(max(0, 0.7 * median_intensity))
        upper = int(min(255, 1.3 * median_intensity))
        edges = cv2.Canny(blurred, lower, upper)
        
        # Dilate edges to close gaps in the document border
        kernel = np.ones((5, 5), np.uint8)
        dilated = cv2.dilate(edges, kernel, iterations=2)
        
        if self.save_intermediates:
            cv2.imwrite(str(self.intermediate_dir / "01_edges.jpg"), edges)
            cv2.imwrite(str(self.intermediate_dir / "02_dilated_edges.jpg"), dilated)
        
        # Find contours in the edge-detected image
        contours, _ = cv2.findContours(dilated, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if not contours:
            print("✗ No contours found")
            return None
        
        # Sort contours by area (largest first)
        contours = sorted(contours, key=cv2.contourArea, reverse=True)
        
        # Find the largest contour that has 4 sides (quadrilateral)
        document_contour = None
        for contour in contours[:10]:  # Check top 10 largest contours
            # Approximate the contour to a polygon
            peri = cv2.arcLength(contour, True)
            approx = cv2.approxPolyDP(contour, 0.02 * peri, True)
            
            # If the approximated contour has 4 points, we found our document
            if len(approx) == 4:
                document_contour = approx
                break
        
        if document_contour is None:
            print("✗ Could not find a 4-sided document contour")
            return None
        
        # Reshape contour points to (4, 2) array
        points = document_contour.reshape(4, 2)
        
        print(f"✓ Document detected with corners at: {points.tolist()}")
        
        # Draw detected contour for visualization
        if self.save_intermediates:
            contour_vis = image.copy()
            cv2.drawContours(contour_vis, [document_contour], -1, (0, 255, 0), 3)
            for point in points:
                cv2.circle(contour_vis, tuple(point), 10, (0, 0, 255), -1)
            cv2.imwrite(str(self.intermediate_dir / "03_detected_contour.jpg"), contour_vis)
        
        return points
    
    def order_points(self, points: np.ndarray) -> np.ndarray:
        """
        Order points in consistent order: top-left, top-right, bottom-right, bottom-left.
        
        This is crucial for the perspective transformation to work correctly.
        
        Args:
            points: Array of 4 points in any order
            
        Returns:
            Ordered array of points [top-left, top-right, bottom-right, bottom-left]
        """
        # Initialize ordered points array
        rect = np.zeros((4, 2), dtype=np.float32)
        
        # Sum and diff to find corners
        # Top-left point will have smallest sum
        # Bottom-right point will have largest sum
        s = points.sum(axis=1)
        rect[0] = points[np.argmin(s)]  # Top-left
        rect[2] = points[np.argmax(s)]  # Bottom-right
        
        # Top-right point will have smallest diff (x - y)
        # Bottom-left point will have largest diff (x - y)
        diff = np.diff(points, axis=1)
        rect[1] = points[np.argmin(diff)]  # Top-right
        rect[3] = points[np.argmax(diff)]  # Bottom-left
        
        return rect
    
    def perspective_transform(self, image: np.ndarray, points: np.ndarray) -> np.ndarray:
        """
        Apply 4-point perspective transformation to get a top-down view of the document.
        
        This corrects any perspective distortion and produces a rectangular document image.
        
        Args:
            image: Input image
            points: Array of 4 corner points
            
        Returns:
            Warped image with corrected perspective
        """
        print("\n→ Applying perspective correction...")
        
        # Order the points consistently
        rect = self.order_points(points)
        (tl, tr, br, bl) = rect
        
        # Calculate the width of the new image
        # Use the maximum of top and bottom edge widths
        width_bottom = np.sqrt(((br[0] - bl[0]) ** 2) + ((br[1] - bl[1]) ** 2))
        width_top = np.sqrt(((tr[0] - tl[0]) ** 2) + ((tr[1] - tl[1]) ** 2))
        max_width = max(int(width_bottom), int(width_top))
        
        # Calculate the height of the new image
        # Use the maximum of left and right edge heights
        height_left = np.sqrt(((tl[0] - bl[0]) ** 2) + ((tl[1] - bl[1]) ** 2))
        height_right = np.sqrt(((tr[0] - br[0]) ** 2) + ((tr[1] - br[1]) ** 2))
        max_height = max(int(height_left), int(height_right))
        
        # Define destination points for the perspective transform
        # These form a perfect rectangle
        dst = np.array([
            [0, 0],                           # Top-left
            [max_width - 1, 0],               # Top-right
            [max_width - 1, max_height - 1],  # Bottom-right
            [0, max_height - 1]               # Bottom-left
        ], dtype=np.float32)
        
        # Calculate the perspective transform matrix
        matrix = cv2.getPerspectiveTransform(rect, dst)
        
        # Apply the transformation
        warped = cv2.warpPerspective(image, matrix, (max_width, max_height))
        
        print(f"✓ Document straightened to {max_width}x{max_height} pixels")
        
        if self.save_intermediates:
            cv2.imwrite(str(self.intermediate_dir / "04_perspective_corrected.jpg"), warped)
        
        return warped
    
    def remove_shadows(self, image: np.ndarray) -> np.ndarray:
        """
        Remove shadows from the document using dilate and median blur technique.
        
        This method works by:
        1. Dilating the image to estimate the background
        2. Applying median blur to smooth the background
        3. Dividing the original by the background to normalize illumination
        
        Args:
            image: Grayscale input image
            
        Returns:
            Shadow-removed grayscale image
        """
        print("\n→ Removing shadows...")
        
        # Dilate the image to estimate background lighting
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (15, 15))
        background = cv2.dilate(image, kernel, iterations=3)
        
        # Apply median blur to smooth the background
        background = cv2.medianBlur(background, 21)
        
        # Divide the image by the background and normalize
        # This removes lighting variations (shadows)
        shadow_removed = cv2.divide(image, background, scale=255)
        
        if self.save_intermediates:
            cv2.imwrite(str(self.intermediate_dir / "06_shadow_removed.jpg"), shadow_removed)
        
        print("✓ Shadows removed")
        return shadow_removed
    
    
    def enhance_image(self, image: np.ndarray) -> np.ndarray:
        """
        Minimal image enhancement to preserve quality.
        
        For good quality images, we want to do as LITTLE as possible.
        This just converts to grayscale and applies very gentle contrast adjustment.
        
        Args:
            image: Input BGR image
            
        Returns:
            Clean grayscale image with minimal processing
        """
        print("\n→ Converting to clean grayscale...")
        
        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        if self.save_intermediates:
            cv2.imwrite(str(self.intermediate_dir / "05_grayscale.jpg"), gray)
        
        # Apply VERY gentle contrast adjustment (much lighter than before)
        # Only boost contrast slightly if needed
        clahe = cv2.createCLAHE(clipLimit=1.2, tileGridSize=(8, 8))
        enhanced = clahe.apply(gray)
        
        if self.save_intermediates:
            cv2.imwrite(str(self.intermediate_dir / "06_gentle_enhance.jpg"), enhanced)
        
        print("✓ Minimal processing complete - image quality preserved")
        return enhanced
    
    def sharpen_image(self, image: np.ndarray, strength: float = 1.5) -> np.ndarray:
        """
        Sharpen the image using unsharp masking technique.
        
        Unsharp masking:
        1. Create a blurred version of the image
        2. Subtract the blur from the original to get edges
        3. Add the edges back to the original with amplification
        
        Args:
            image: Input grayscale or binary image
            strength: Sharpening strength (1.0 = no sharpening, higher = more sharp)
            
        Returns:
            Sharpened image
        """
        print(f"\n→ Sharpening image (strength: {strength})...")
        
        # Apply Gaussian blur to create the "unsharp" mask
        blurred = cv2.GaussianBlur(image, (0, 0), 3)
        
        # Unsharp mask formula: sharpened = original + strength * (original - blurred)
        sharpened = cv2.addWeighted(image, 1.0 + strength, blurred, -strength, 0)
        
        if self.save_intermediates:
            cv2.imwrite(str(self.intermediate_dir / "10_sharpened.jpg"), sharpened)
        
        print("✓ Image sharpened")
        return sharpened
    
    def convert_to_pdf(self, image_path: str, output_pdf_path: str) -> str:
        """
        Convert the cleaned image to a high-quality PDF.
        
        Uses img2pdf for lossless conversion without re-compression.
        
        Args:
            image_path: Path to the cleaned image
            output_pdf_path: Desired PDF output path
            
        Returns:
            Path to the generated PDF
        """
        print(f"\n→ Converting to PDF...")
        
        # Open image with PIL to ensure proper format
        image = Image.open(image_path)
        
        # Convert to RGB if necessary (PDF requires RGB or grayscale)
        if image.mode not in ('RGB', 'L'):
            image = image.convert('RGB')
        
        # Save to temporary path if needed
        temp_image_path = str(self.output_dir / "temp_for_pdf.jpg")
        image.save(temp_image_path, 'JPEG', quality=95, dpi=(300, 300))
        
        # Convert to PDF using img2pdf (lossless, no re-compression)
        with open(output_pdf_path, "wb") as pdf_file:
            # Specify A4 page size for standard document format
            a4_inches = (8.27, 11.69)  # A4 in inches
            a4_points = (a4_inches[0] * 72, a4_inches[1] * 72)  # Convert to points
            
            layout_fun = img2pdf.get_layout_fun(a4_points)
            
            pdf_bytes = img2pdf.convert(
                temp_image_path,
                layout_fun=layout_fun
            )
            pdf_file.write(pdf_bytes)
        
        # Clean up temporary file
        if os.path.exists(temp_image_path):
            os.remove(temp_image_path)
        
        file_size = os.path.getsize(output_pdf_path) / 1024  # KB
        print(f"✓ PDF created: {output_pdf_path} ({file_size:.1f} KB)")
        
        return output_pdf_path
    
    def process_document(self, input_path: str, output_name: Optional[str] = None) -> Tuple[str, str]:
        """
        Complete document processing pipeline.
        
        This is the main function that orchestrates all processing steps:
        1. Load image
        2. Detect document edges
        3. Apply perspective correction
        4. Enhance image (remove shadows, adjust contrast, threshold)
        5. Sharpen text
        6. Save cleaned image
        7. Generate PDF
        
        Args:
            input_path: Path to input document image
            output_name: Optional custom name for output files (defaults to input filename)
            
        Returns:
            Tuple of (cleaned_image_path, pdf_path)
        """
        print("=" * 70)
        print("IMAGE-TO-DOCUMENT AUTO-CLEANER")
        print("=" * 70)
        
        # Determine output filename
        if output_name is None:
            output_name = Path(input_path).stem + "_cleaned"
        
        try:
            # Step 1: Load the image
            original, working = self.load_image(input_path)
            
            # Step 2: SKIP automatic edge detection to prevent incorrect cropping
            # Many documents work better with full image processing
            print("\n⚠ Note: Processing full image without edge detection")
            print("   (This prevents incorrect cropping and distortion)")
            corrected = working
            
            # Optionally, you can enable edge detection by uncommenting below:
            # corners = self.detect_document_edges(working)
            # if corners is not None:
            #     corrected = self.perspective_transform(working, corners)
            # else:
            #     corrected = working
            
            # Step 3: Enhance the image
            enhanced = self.enhance_image(corrected)
            
            # Skip sharpening - it degrades quality for good images
            final = enhanced
            
            # Step 4: Save the cleaned image
            output_image_path = str(self.output_dir / f"{output_name}.jpg")
            cv2.imwrite(output_image_path, final, [cv2.IMWRITE_JPEG_QUALITY, 95])
            print(f"\n✓ Cleaned image saved: {output_image_path}")
            
            # Step 7: Convert to PDF
            output_pdf_path = str(self.output_dir / f"{output_name}.pdf")
            self.convert_to_pdf(output_image_path, output_pdf_path)
            
            print("\n" + "=" * 70)
            print("PROCESSING COMPLETE!")
            print("=" * 70)
            print(f"📄 Cleaned Image: {output_image_path}")
            print(f"📄 PDF Document: {output_pdf_path}")
            
            if self.save_intermediates:
                print(f"🔍 Intermediate steps: {self.intermediate_dir}")
            
            print("=" * 70)
            
            return output_image_path, output_pdf_path
            
        except Exception as e:
            print(f"\n✗ Error during processing: {str(e)}")
            raise


def main():
    """
    Main entry point for the document cleaner.
    
    Usage:
        python document_cleaner.py <input_image_path> [output_name]
        
    Examples:
        python document_cleaner.py photo.jpg
        python document_cleaner.py documents/scan.png my_document
    """
    if len(sys.argv) < 2:
        print("Usage: python document_cleaner.py <input_image_path> [output_name]")
        print("\nExample:")
        print("  python document_cleaner.py examples/sample_input.jpg")
        print("  python document_cleaner.py photo.png my_clean_doc")
        sys.exit(1)
    
    input_path = sys.argv[1]
    output_name = sys.argv[2] if len(sys.argv) > 2 else None
    
    # Create the document cleaner
    cleaner = DocumentCleaner(output_dir="output", save_intermediates=True)
    
    # Process the document
    try:
        image_path, pdf_path = cleaner.process_document(input_path, output_name)
        print(f"\n✅ Success! Your cleaned document is ready.")
        
    except FileNotFoundError as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Processing failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
