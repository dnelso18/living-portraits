"""
Compositing Service
Composes portrait with background scenes
"""

import cv2
import numpy as np
from pathlib import Path
from PIL import Image, ImageEnhance
from typing import Tuple, Optional

class Compositor:
    """Composites portraits with background scenes"""

    def __init__(self):
        self.project_root = Path(__file__).parent.parent.parent
        self.composites_path = self.project_root / "data" / "composites"
        self.composites_path.mkdir(parents=True, exist_ok=True)

        print("[Compositor] Initialized")

    def composite_portrait_with_scene(
        self,
        portrait_path: str,  # Path to portrait with transparent background
        scene_path: str,     # Path to scene background
        portrait_scale: float = 0.8,  # Scale portrait relative to scene
        position: Tuple[float, float] = (0.5, 0.5),  # Normalized position (0-1)
        match_lighting: bool = True,  # Match portrait lighting to scene
        add_shadow: bool = True,  # Add subtle shadow behind portrait
        output_path: Optional[str] = None
    ) -> Image.Image:
        """
        Composite portrait with scene background

        Args:
            portrait_path: Path to portrait image (RGBA with transparent background)
            scene_path: Path to scene background image
            portrait_scale: Scale factor for portrait (0.0 - 1.0)
            position: (x, y) normalized position on scene (0.5, 0.5 = center)
            match_lighting: Apply color grading to match scene lighting
            add_shadow: Add soft shadow behind portrait
            output_path: Optional path to save output

        Returns:
            Composited PIL Image
        """
        print(f"[Compositor] Compositing portrait with scene...")

        # Load images
        portrait = Image.open(portrait_path).convert('RGBA')
        scene = Image.open(scene_path).convert('RGB')

        # Resize portrait to fit scene
        portrait_resized = self._resize_portrait(portrait, scene, portrait_scale)

        # Create shadow if requested
        if add_shadow:
            shadow = self._create_shadow(portrait_resized)
        else:
            shadow = None

        # Calculate position
        pos_x, pos_y = self._calculate_position(
            portrait_resized.size,
            scene.size,
            position
        )

        # Convert scene to RGBA for compositing
        scene_rgba = scene.convert('RGBA')

        # Apply shadow first if it exists
        if shadow is not None:
            shadow_offset = (10, 10)  # Slight offset for shadow
            shadow_pos = (pos_x + shadow_offset[0], pos_y + shadow_offset[1])
            scene_rgba = Image.alpha_composite(scene_rgba, shadow)

        # Apply lighting match if requested
        if match_lighting:
            portrait_resized = self._match_lighting(portrait_resized, scene)

        # Create a layer for the portrait at the correct position
        portrait_layer = Image.new('RGBA', scene.size, (0, 0, 0, 0))
        portrait_layer.paste(portrait_resized, (pos_x, pos_y), portrait_resized)

        # Composite portrait onto scene
        result = Image.alpha_composite(scene_rgba, portrait_layer)

        # Convert to RGB for final output
        result_rgb = result.convert('RGB')

        # Save if output path provided
        if output_path:
            result_rgb.save(output_path, "PNG", optimize=True)
            print(f"[Compositor] Saved composite: {output_path}")

        print(f"[Compositor] Compositing complete")
        return result_rgb

    def _resize_portrait(
        self,
        portrait: Image.Image,
        scene: Image.Image,
        scale: float
    ) -> Image.Image:
        """Resize portrait to fit scene with given scale"""
        scene_width, scene_height = scene.size
        portrait_width, portrait_height = portrait.size

        # Calculate target size based on scene height and scale
        target_height = int(scene_height * scale)
        aspect_ratio = portrait_width / portrait_height
        target_width = int(target_height * aspect_ratio)

        # Resize portrait
        resized = portrait.resize(
            (target_width, target_height),
            Image.Resampling.LANCZOS
        )

        return resized

    def _calculate_position(
        self,
        portrait_size: Tuple[int, int],
        scene_size: Tuple[int, int],
        position: Tuple[float, float]
    ) -> Tuple[int, int]:
        """Calculate pixel position from normalized position"""
        portrait_width, portrait_height = portrait_size
        scene_width, scene_height = scene_size
        norm_x, norm_y = position

        # Calculate centered position
        pos_x = int((scene_width - portrait_width) * norm_x)
        pos_y = int((scene_height - portrait_height) * norm_y)

        return (pos_x, pos_y)

    def _create_shadow(
        self,
        portrait: Image.Image,
        blur_radius: int = 20,
        opacity: float = 0.3
    ) -> Image.Image:
        """Create a soft shadow from portrait alpha channel"""
        # Extract alpha channel
        alpha = portrait.split()[3]

        # Create shadow image (black with alpha)
        shadow = Image.new('RGBA', portrait.size, (0, 0, 0, 0))
        shadow_alpha = Image.eval(alpha, lambda a: int(a * opacity))

        # Apply shadow color
        shadow_data = np.array(shadow)
        alpha_data = np.array(shadow_alpha)
        shadow_data[:, :, 3] = alpha_data

        shadow = Image.fromarray(shadow_data, 'RGBA')

        # Blur shadow
        from PIL import ImageFilter
        shadow = shadow.filter(ImageFilter.GaussianBlur(blur_radius))

        return shadow

    def _match_lighting(
        self,
        portrait: Image.Image,
        scene: Image.Image
    ) -> Image.Image:
        """
        Match portrait lighting/color to scene
        Simple implementation using average color adjustment
        """
        # Calculate average color of scene
        scene_rgb = scene.convert('RGB')
        scene_array = np.array(scene_rgb)
        scene_avg = scene_array.mean(axis=(0, 1))

        # Calculate average color of portrait (ignoring transparent parts)
        portrait_rgb = portrait.convert('RGB')
        portrait_alpha = portrait.split()[3]
        portrait_array = np.array(portrait_rgb)
        alpha_array = np.array(portrait_alpha)

        # Calculate average only for non-transparent pixels
        mask = alpha_array > 128
        if mask.any():
            portrait_avg = portrait_array[mask].mean(axis=0)
        else:
            portrait_avg = portrait_array.mean(axis=(0, 1))

        # Calculate color adjustment ratio
        ratio = scene_avg / (portrait_avg + 1e-6)  # Avoid division by zero

        # Limit ratio to avoid extreme adjustments
        ratio = np.clip(ratio, 0.8, 1.2)

        # Apply color adjustment
        adjusted_array = portrait_array * ratio
        adjusted_array = np.clip(adjusted_array, 0, 255).astype(np.uint8)

        # Create adjusted portrait
        adjusted_rgb = Image.fromarray(adjusted_array, 'RGB')

        # Combine with original alpha channel
        adjusted_rgba = Image.merge('RGBA', [
            adjusted_rgb.split()[0],
            adjusted_rgb.split()[1],
            adjusted_rgb.split()[2],
            portrait.split()[3]
        ])

        return adjusted_rgba

    def composite_video_frame(
        self,
        frame_path: str,
        scene_path: str,
        **kwargs
    ) -> Image.Image:
        """
        Composite a single video frame with background
        Wrapper around composite_portrait_with_scene for video processing
        """
        return self.composite_portrait_with_scene(
            frame_path,
            scene_path,
            **kwargs
        )
