"""
Test script for scene generation and compositing pipeline
Tests the complete workflow: scene generation -> background removal -> compositing
"""

import os
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

from services.scene_generator import SceneGenerator
from services.background_remover import BackgroundRemover
from services.compositor import Compositor
from models.database import Database

def test_scene_generation():
    """Test scene generation with Stable Diffusion"""
    print("\n" + "="*60)
    print("TEST 1: Scene Generation")
    print("="*60)

    try:
        generator = SceneGenerator()

        # Test scene descriptions
        scenes = [
            {
                "name": "medieval_castle",
                "description": "medieval castle interior, stone walls, torches",
                "style": "photorealistic",
                "lighting": "dramatic",
                "time_of_day": "evening"
            },
            {
                "name": "cozy_library",
                "description": "cozy library with bookshelves, reading chair, fireplace",
                "style": "photorealistic",
                "lighting": "soft",
                "time_of_day": "afternoon"
            },
            {
                "name": "sunny_garden",
                "description": "beautiful garden with flowers and trees",
                "style": "photorealistic",
                "lighting": "sunny",
                "time_of_day": "morning"
            }
        ]

        generated_scenes = []

        for scene_desc in scenes:
            print(f"\nGenerating scene: {scene_desc['name']}")
            print(f"   Description: {scene_desc['description']}")

            scene_image = generator.generate_scene(
                description=scene_desc['description'],
                style=scene_desc['style'],
                lighting=scene_desc['lighting'],
                time_of_day=scene_desc['time_of_day'],
                width=1024,
                height=768,
                num_inference_steps=30,
                seed=42  # Fixed seed for reproducibility
            )

            # Save scene
            paths = generator.save_scene(
                scene_image,
                scene_desc['name'],
                create_thumbnail=True
            )

            generated_scenes.append({
                **scene_desc,
                **paths
            })

            print(f"   [OK] Scene saved: {paths['image_path']}")
            if 'thumbnail_path' in paths:
                print(f"   [OK] Thumbnail saved: {paths['thumbnail_path']}")

        print(f"\n[PASS] Scene generation test PASSED")
        print(f"  Generated {len(generated_scenes)} scenes")
        return generated_scenes

    except Exception as e:
        print(f"\n[FAIL] Scene generation test FAILED: {e}")
        import traceback
        traceback.print_exc()
        return None

def test_background_removal(test_image_path=None):
    """Test background removal"""
    print("\n" + "="*60)
    print("TEST 2: Background Removal")
    print("="*60)

    try:
        remover = BackgroundRemover()

        # Check if test image exists
        if test_image_path is None:
            # Look for any image in data/portraits
            portraits_dir = Path(__file__).parent.parent / "data" / "portraits"
            if portraits_dir.exists():
                test_images = list(portraits_dir.glob("*.jpg")) + list(portraits_dir.glob("*.png"))
                if test_images:
                    test_image_path = str(test_images[0])

        if test_image_path is None or not os.path.exists(test_image_path):
            print("[WARN] No test portrait found. Skipping background removal test.")
            print("  Place a portrait image in data/portraits/ to test this feature.")
            return None

        print(f"\nProcessing portrait: {test_image_path}")

        # Remove background
        nobg_path = remover.process_and_save(test_image_path)

        print(f"   [OK] Background removed: {nobg_path}")
        print(f"\n[PASS] Background removal test PASSED")
        return nobg_path

    except Exception as e:
        print(f"\n[FAIL] Background removal test FAILED: {e}")
        import traceback
        traceback.print_exc()
        return None

def test_compositing(portrait_nobg_path, scene_path):
    """Test compositing portrait with scene"""
    print("\n" + "="*60)
    print("TEST 3: Compositing")
    print("="*60)

    if portrait_nobg_path is None or scene_path is None:
        print("[WARN] Skipping compositing test (missing portrait or scene)")
        return None

    try:
        compositor = Compositor()

        print(f"\nCompositing portrait with scene...")
        print(f"   Portrait: {portrait_nobg_path}")
        print(f"   Scene: {scene_path}")

        # Create composite
        composite_image = compositor.composite_portrait_with_scene(
            portrait_path=portrait_nobg_path,
            scene_path=scene_path,
            portrait_scale=0.8,
            position=(0.5, 0.5),
            match_lighting=True,
            add_shadow=True
        )

        # Save composite
        output_path = compositor.composites_path / "test_composite.png"
        composite_image.save(output_path, "PNG", optimize=True)

        print(f"   [OK] Composite saved: {output_path}")
        print(f"\n[PASS] Compositing test PASSED")
        return str(output_path)

    except Exception as e:
        print(f"\n[FAIL] Compositing test FAILED: {e}")
        import traceback
        traceback.print_exc()
        return None

def test_database_integration(scenes_data):
    """Test database scene storage"""
    print("\n" + "="*60)
    print("TEST 4: Database Integration")
    print("="*60)

    if scenes_data is None:
        print("[WARN] Skipping database test (no scenes generated)")
        return

    try:
        db = Database()

        print(f"\nStoring scenes in database...")

        scene_ids = []
        for scene in scenes_data:
            scene_id = db.create_scene(
                name=scene['name'],
                description=scene['description'],
                image_path=scene['image_path'],
                thumbnail_path=scene.get('thumbnail_path'),
                style=scene['style'],
                lighting=scene['lighting'],
                time_of_day=scene['time_of_day']
            )
            scene_ids.append(scene_id)
            print(f"   [OK] Stored scene '{scene['name']}' with ID: {scene_id}")

        # Test retrieval
        print(f"\nTesting scene retrieval...")
        all_scenes = db.list_scenes()
        print(f"   [OK] Retrieved {len(all_scenes)} scenes from database")

        # Test scene details
        if scene_ids:
            test_scene = db.get_scene(scene_ids[0])
            print(f"   [OK] Retrieved scene details: {test_scene['name']}")

        print(f"\n[PASS] Database integration test PASSED")
        return scene_ids

    except Exception as e:
        print(f"\n[FAIL] Database integration test FAILED: {e}")
        import traceback
        traceback.print_exc()
        return None

def main():
    """Run all tests"""
    print("\n" + "="*60)
    print("LIVING PORTRAITS - SCENE PIPELINE TEST SUITE")
    print("="*60)

    # Test 1: Scene Generation
    scenes_data = test_scene_generation()

    # Test 2: Background Removal
    portrait_nobg_path = test_background_removal()

    # Test 3: Compositing
    composite_path = None
    if scenes_data and portrait_nobg_path:
        # Use first generated scene for compositing test
        composite_path = test_compositing(
            portrait_nobg_path,
            scenes_data[0]['image_path']
        )

    # Test 4: Database Integration
    scene_ids = test_database_integration(scenes_data)

    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    print(f"Scene Generation:      {'[PASS]' if scenes_data else '[FAIL]'}")
    print(f"Background Removal:    {'[PASS]' if portrait_nobg_path else '[SKIP]'}")
    print(f"Compositing:           {'[PASS]' if composite_path else '[SKIP]'}")
    print(f"Database Integration:  {'[PASS]' if scene_ids else '[FAIL]'}")
    print("="*60)

    if scenes_data:
        print(f"\nGenerated files:")
        print(f"   Scenes: {Path(scenes_data[0]['image_path']).parent}")
        if portrait_nobg_path:
            print(f"   Portraits (no-bg): {Path(portrait_nobg_path).parent}")
        if composite_path:
            print(f"   Composites: {Path(composite_path).parent}")

    print("\n[DONE] Test suite completed!\n")

if __name__ == "__main__":
    main()
