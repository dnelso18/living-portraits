"""
Setup Script for Living Portraits System
Initializes database and creates first portrait
"""

import sys
import os
from pathlib import Path

# Add backend to path
sys.path.append(os.path.dirname(__file__))

from models.database import Database
from services.animation_generator import AnimationGenerator

def setup():
    """Initialize the Living Portraits system"""
    print("="*60)
    print("Living Portraits System Setup")
    print("="*60)
    print()

    # Initialize database
    print("[1/3] Initializing database...")
    db = Database()
    print("[OK] Database initialized")
    print()

    # Check for existing portraits
    portraits = db.list_portraits(active_only=False)
    if portraits:
        print(f"[2/3] Found {len(portraits)} existing portrait(s):")
        for p in portraits:
            print(f"  - {p['name']} (ID: {p['id']})")
        print()
    else:
        # Create first portrait
        print("[2/3] Creating first portrait...")
        project_root = Path(__file__).parent.parent
        photo_path = project_root / "data" / "photos" / "DSC_7692.jpg"

        if not photo_path.exists():
            print(f"✗ Portrait image not found at: {photo_path}")
            print("  Please place a portrait image in data/photos/")
            return False

        portrait_id = db.create_portrait(
            name="Portrait 1",
            source_image_path=str(photo_path),
            description="First living portrait"
        )
        print(f"[OK] Created portrait (ID: {portrait_id})")
        print()

    # Check generation status
    print("[3/3] Checking animation generation status...")
    generator = AnimationGenerator(db)

    portrait_id = portraits[0]['id'] if portraits else 1
    status = generator.get_generation_status(portrait_id)

    print(f"\nPortrait: {status['portrait_name']}")
    print("\nAnimation Status:")
    for state, info in status['states'].items():
        ready_marker = "[OK]" if info['ready'] else "[  ]"
        print(f"  {ready_marker} {state:12s}: {info['generated']}/{info['total']} generated")

    print()
    print("="*60)
    print("Setup Complete!")
    print("="*60)
    print()

    # Check if animations need to be generated
    total_generated = sum(info['generated'] for info in status['states'].values())
    if total_generated == 0:
        print("[WARNING] No animations generated yet!")
        print()
        print("To generate animations, run:")
        print(f"  python backend/generate_animations.py --portrait-id {portrait_id}")
        print()
        print("This will take approximately 1-2 hours depending on your GPU.")
        print()

    return True

if __name__ == "__main__":
    setup()
