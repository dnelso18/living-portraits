"""
Scene Generation Service
Generates environmental backgrounds using Stable Diffusion
"""

import os
import torch
from pathlib import Path
from PIL import Image
from diffusers import StableDiffusionPipeline, DPMSolverMultistepScheduler
from typing import Optional, Dict

class SceneGenerator:
    """Generates realistic scene backgrounds using Stable Diffusion"""

    def __init__(self, model_id: str = "runwayml/stable-diffusion-v1-5"):
        self.project_root = Path(__file__).parent.parent.parent
        self.scenes_path = self.project_root / "data" / "scenes"
        self.scenes_path.mkdir(parents=True, exist_ok=True)

        self.model_id = model_id
        self.pipe = None
        self.device = "cuda" if torch.cuda.is_available() else "cpu"

        print(f"[SceneGenerator] Device: {self.device}")

    def _load_pipeline(self):
        """Lazy load the Stable Diffusion pipeline"""
        if self.pipe is None:
            print(f"[SceneGenerator] Loading model: {self.model_id}")

            self.pipe = StableDiffusionPipeline.from_pretrained(
                self.model_id,
                torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
                safety_checker=None,  # Disable safety checker for faster inference
                requires_safety_checker=False
            )

            # Use faster scheduler
            self.pipe.scheduler = DPMSolverMultistepScheduler.from_config(
                self.pipe.scheduler.config
            )

            self.pipe = self.pipe.to(self.device)

            # Enable memory optimizations
            if self.device == "cuda":
                try:
                    # Try to enable xformers if available
                    self.pipe.enable_xformers_memory_efficient_attention()
                    print("[SceneGenerator] XFormers enabled for faster inference")
                except Exception as e:
                    print(f"[SceneGenerator] XFormers not available (this is optional): {e}")
                    # Fall back to standard attention - still works fine
                    print("[SceneGenerator] Using standard attention mechanism")

            print("[SceneGenerator] Model loaded successfully")

    def generate_scene(
        self,
        description: str,
        style: str = "photorealistic",
        lighting: str = "natural",
        time_of_day: str = "afternoon",
        width: int = 1024,
        height: int = 768,
        num_inference_steps: int = 30,
        guidance_scale: float = 7.5,
        seed: Optional[int] = None
    ) -> Image.Image:
        """
        Generate a scene background from text description

        Args:
            description: Text description of the scene
            style: Art style (photorealistic, artistic, anime, etc.)
            lighting: Lighting type (natural, dramatic, moody, sunny, etc.)
            time_of_day: Time of day (morning, afternoon, evening, night)
            width: Image width in pixels
            height: Image height in pixels
            num_inference_steps: Number of denoising steps (higher = better quality, slower)
            guidance_scale: How closely to follow the prompt
            seed: Random seed for reproducibility

        Returns:
            PIL Image of the generated scene
        """
        self._load_pipeline()

        # Construct enhanced prompt
        prompt = self._build_prompt(description, style, lighting, time_of_day)

        # Negative prompt to avoid unwanted elements
        negative_prompt = (
            "people, person, human, face, portrait, figures, animals, pets, "
            "blurry, low quality, distorted, ugly, bad art, watermark, text, "
            "signature, out of frame"
        )

        print(f"[SceneGenerator] Generating scene...")
        print(f"[SceneGenerator] Prompt: {prompt}")

        # Set seed for reproducibility
        generator = None
        if seed is not None:
            generator = torch.Generator(device=self.device).manual_seed(seed)

        # Generate image
        with torch.no_grad():
            result = self.pipe(
                prompt=prompt,
                negative_prompt=negative_prompt,
                width=width,
                height=height,
                num_inference_steps=num_inference_steps,
                guidance_scale=guidance_scale,
                generator=generator
            )

        image = result.images[0]
        print(f"[SceneGenerator] Scene generated: {width}x{height}")

        return image

    def _build_prompt(
        self,
        description: str,
        style: str,
        lighting: str,
        time_of_day: str
    ) -> str:
        """Build enhanced prompt from parameters"""

        # Style modifiers
        style_prompts = {
            "photorealistic": "photorealistic, high resolution, detailed, professional photography",
            "artistic": "artistic, painterly, beautiful composition, artistic lighting",
            "anime": "anime style, vibrant colors, clean lines",
            "cinematic": "cinematic, dramatic, movie scene, high quality",
            "fantasy": "fantasy art, magical, ethereal, enchanting"
        }

        # Lighting modifiers
        lighting_prompts = {
            "natural": "natural lighting, soft shadows",
            "dramatic": "dramatic lighting, strong contrast, chiaroscuro",
            "moody": "moody atmosphere, atmospheric lighting",
            "sunny": "bright sunny day, warm sunlight",
            "soft": "soft diffused lighting, gentle shadows",
            "golden_hour": "golden hour lighting, warm glow"
        }

        # Time of day modifiers
        time_prompts = {
            "morning": "early morning light, fresh atmosphere",
            "afternoon": "afternoon light, clear visibility",
            "evening": "evening light, warm tones, sunset glow",
            "night": "night scene, moonlight, atmospheric night lighting"
        }

        # Build final prompt
        parts = [description]

        if style in style_prompts:
            parts.append(style_prompts[style])

        if lighting in lighting_prompts:
            parts.append(lighting_prompts[lighting])

        if time_of_day in time_prompts:
            parts.append(time_prompts[time_of_day])

        # Add general quality modifiers
        parts.append("empty scene, no people, interior/exterior background")

        return ", ".join(parts)

    def save_scene(
        self,
        image: Image.Image,
        name: str,
        create_thumbnail: bool = True
    ) -> Dict[str, str]:
        """
        Save scene image and optionally create thumbnail

        Returns:
            Dictionary with image_path and thumbnail_path
        """
        # Save full resolution image
        image_filename = f"{name}.png"
        image_path = self.scenes_path / image_filename
        image.save(image_path, "PNG", optimize=True)

        result = {"image_path": str(image_path)}

        # Create thumbnail
        if create_thumbnail:
            thumbnail = image.copy()
            thumbnail.thumbnail((256, 256), Image.Resampling.LANCZOS)
            thumbnail_filename = f"{name}_thumb.png"
            thumbnail_path = self.scenes_path / thumbnail_filename
            thumbnail.save(thumbnail_path, "PNG", optimize=True)
            result["thumbnail_path"] = str(thumbnail_path)

        print(f"[SceneGenerator] Saved scene: {image_path}")
        return result

    def generate_and_save(
        self,
        description: str,
        name: str,
        **kwargs
    ) -> Dict[str, str]:
        """
        Generate scene and save it in one operation

        Returns:
            Dictionary with image_path and thumbnail_path
        """
        image = self.generate_scene(description, **kwargs)
        return self.save_scene(image, name)
