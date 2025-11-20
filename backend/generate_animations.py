"""
Animation Generation Script
Pre-generates all animation clips for a portrait
"""

import sys
import os
import argparse
from pathlib import Path

# Add backend to path
sys.path.append(os.path.dirname(__file__))

from models.database import Database
from services.animation_generator import AnimationGenerator
from config.state_config import PortraitState

def main():
    parser = argparse.ArgumentParser(description='Generate animations for a portrait')
    parser.add_argument('--portrait-id', type=int, default=1,
                       help='Portrait ID to generate animations for')
    parser.add_argument('--states', nargs='*', choices=['IDLE', 'NOTICING', 'GREETING', 'RETURNING'],
                       help='Specific states to generate (default: all)')
    parser.add_argument('--skip-existing', action='store_true',
                       help='Skip clips that are already generated')
    parser.add_argument('--yes', '-y', action='store_true',
                       help='Skip confirmation prompt')

    args = parser.parse_args()

    print("="*70)
    print(" Living Portraits - Animation Generation")
    print("="*70)
    print()

    # Initialize services
    db = Database()
    generator = AnimationGenerator(db)

    # Check portrait exists
    portrait = db.get_portrait(args.portrait_id)
    if not portrait:
        print(f"✗ Error: Portrait {args.portrait_id} not found")
        return 1

    print(f"Portrait: {portrait['name']}")
    print(f"Image: {portrait['source_image_path']}")
    print()

    # Determine states to generate
    if args.states:
        states = [PortraitState(s) for s in args.states]
        print(f"Generating states: {', '.join(args.states)}")
    else:
        states = None
        print("Generating all states: IDLE, NOTICING, GREETING, RETURNING")

    print()
    print("[WARNING] This process will take 1-2 hours depending on your GPU!")
    print("Each video clip takes ~2-3 minutes to render.")
    print()

    if not args.yes:
        response = input("Continue? (yes/no): ")
        if response.lower() not in ['yes', 'y']:
            print("Cancelled.")
            return 0

    print()
    print("Starting generation...")
    print("="*70)
    print()

    # Generate animations
    summary = generator.pre_generate_portrait_animations(
        portrait_id=args.portrait_id,
        states_to_generate=states
    )

    # Print summary
    print()
    print("="*70)
    print(" Generation Summary")
    print("="*70)
    print(f"Total Clips: {summary['total_clips']}")
    print(f"Successful: {summary['successful']}")
    print(f"Failed: {summary['failed']}")
    print()

    if summary['failed'] > 0:
        print("Failed clips:")
        for clip in summary['clips']:
            if 'failed' in clip.get('status', ''):
                print(f"  - {clip['name']}: {clip['status']}")
        print()

    print("[SUCCESS] Animation generation complete!")
    print()
    print("You can now start the API server:")
    print("  python backend/app.py")
    print()

    return 0

if __name__ == "__main__":
    sys.exit(main())
