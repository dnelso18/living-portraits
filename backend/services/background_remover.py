"""
Background Removal Service
Removes background from portrait images using rembg
"""

import os
from pathlib import Path
from PIL import Image
from rembg import remove
import numpy as np
from typing import Optional

class BackgroundRemover:
    """Removes backgrounds from portrait images"""

    def __init__(self):
        self.project_root = Path(__file__).parent.parent.parent
        self.portraits_path = self.project_root / "data" / "portraits_nobg"
        self.portraits_path.mkdir(parents=True, exist_ok=True)

        print("[BackgroundRemover] Initialized")

    def remove_background(
        self,
        image_path: str,
        alpha_matting: bool = True,
        alpha_matting_foreground_threshold: int = 240,
        alpha_matting_background_threshold: int = 10
    ) -> Image.Image:
        """
        Remove background from an image

        Args:
            image_path: Path to the input image
            alpha_matting: Use alpha matting for better edge quality
            alpha_matting_foreground_threshold: Foreground threshold for alpha matting
            alpha_matting_background_threshold: Background threshold for alpha matting

        Returns:
            PIL Image with transparent background (RGBA)
        """
        print(f"[BackgroundRemover] Processing: {image_path}")

        # Load image
        input_image = Image.open(image_path)

        # Convert to RGB if needed (rembg expects RGB or RGBA)
        if input_image.mode not in ['RGB', 'RGBA']:
            input_image = input_image.convert('RGB')

        # Remove background
        output_image = remove(
            input_image,
            alpha_matting=alpha_matting,
            alpha_matting_foreground_threshold=alpha_matting_foreground_threshold,
            alpha_matting_background_threshold=alpha_matting_background_threshold,
            post_process_mask=True  # Apply morphological operations for cleaner edges
        )

        print(f"[BackgroundRemover] Background removed successfully")
        return output_image

    def save_nobg_image(
        self,
        image: Image.Image,
        original_filename: str
    ) -> str:
        """
        Save image with removed background

        Returns:
            Path to saved image
        """
        # Create filename
        base_name = Path(original_filename).stem
        output_filename = f"{base_name}_nobg.png"
        output_path = self.portraits_path / output_filename

        # Save as PNG to preserve transparency
        image.save(output_path, "PNG", optimize=True)

        print(f"[BackgroundRemover] Saved: {output_path}")
        return str(output_path)

    def process_and_save(
        self,
        image_path: str,
        **kwargs
    ) -> str:
        """
        Remove background and save in one operation

        Returns:
            Path to saved no-background image
        """
        nobg_image = self.remove_background(image_path, **kwargs)
        return self.save_nobg_image(nobg_image, image_path)

    def create_mask(
        self,
        image: Image.Image
    ) -> Image.Image:
        """
        Extract alpha channel as a binary mask

        Returns:
            Grayscale mask image
        """
        if image.mode != 'RGBA':
            raise ValueError("Image must have alpha channel (RGBA)")

        # Extract alpha channel
        alpha = image.split()[3]

        return alpha
