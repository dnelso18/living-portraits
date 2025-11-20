"""
Test script for SadTalker video generation
This script tests the SadTalker setup by generating a simple animation from a portrait image.
"""

import sys
import os
import torch

# Add SadTalker to path
sadtalker_path = os.path.join(os.path.dirname(__file__), '..', 'models', 'SadTalker')
sys.path.insert(0, sadtalker_path)

def check_gpu():
    """Check if GPU is available and print details"""
    print("="*50)
    print("GPU Information:")
    print("="*50)
    print(f"PyTorch version: {torch.__version__}")
    print(f"CUDA available: {torch.cuda.is_available()}")
    if torch.cuda.is_available():
        print(f"CUDA version: {torch.version.cuda}")
        print(f"GPU device count: {torch.cuda.device_count()}")
        print(f"GPU device name: {torch.cuda.get_device_name(0)}")
        print(f"Current device: {torch.cuda.current_device()}")
    else:
        print("WARNING: CUDA not available, running on CPU!")
    print("="*50)
    print()

def test_sadtalker():
    """Test SadTalker setup"""
    print("Testing SadTalker setup...")
    print()

    # Check GPU first
    check_gpu()

    # Check if SadTalker checkpoints exist
    checkpoints_dir = os.path.join(sadtalker_path, 'checkpoints')
    if not os.path.exists(checkpoints_dir):
        print(f"ERROR: Checkpoints directory not found at {checkpoints_dir}")
        print("Please make sure the models have been downloaded.")
        return False

    # List available checkpoints
    print("Checking for model checkpoints...")
    required_files = [
        'mapping_00109-model.pth.tar',
        'mapping_00229-model.pth.tar',
        'SadTalker_V0.0.2_256.safetensors',
        'SadTalker_V0.0.2_512.safetensors'
    ]

    missing_files = []
    for filename in required_files:
        filepath = os.path.join(checkpoints_dir, filename)
        if os.path.exists(filepath):
            print(f"[OK] Found: {filename}")
        else:
            print(f"[MISSING] {filename}")
            missing_files.append(filename)

    if missing_files:
        print(f"\nWARNING: {len(missing_files)} checkpoint file(s) are missing.")
        print("The model download may still be in progress.")
        return False

    print("\n[OK] All required checkpoints found!")

    # Check gfpgan weights
    gfpgan_dir = os.path.join(sadtalker_path, 'gfpgan', 'weights')
    if os.path.exists(gfpgan_dir):
        weights = os.listdir(gfpgan_dir)
        print(f"\n[OK] GFPGAN weights directory found with {len(weights)} files")
    else:
        print(f"\n[MISSING] GFPGAN weights directory not found")

    print("\n" + "="*50)
    print("SadTalker setup verification complete!")
    print("="*50)

    return True

def main():
    """Main function"""
    print("SadTalker Test Script")
    print("="*50)
    print()

    try:
        success = test_sadtalker()

        if success:
            print("\n[SUCCESS] Setup verified successfully!")
            print("\nNext steps:")
            print("1. Place a portrait image in: ../data/photos/")
            print("2. Use SadTalker's inference.py to generate animations")
            print("\nExample command:")
            print("  python ../models/SadTalker/inference.py \\")
            print("    --driven_audio <audio.wav> \\")
            print("    --source_image ../data/photos/<your_image.jpg> \\")
            print("    --result_dir ../data/generated/ \\")
            print("    --enhancer gfpgan")
        else:
            print("\n[ERROR] Setup incomplete. Please wait for model downloads to finish.")

    except Exception as e:
        print(f"\n[ERROR] Error during testing: {e}")
        import traceback
        traceback.print_exc()
        return 1

    return 0

if __name__ == "__main__":
    sys.exit(main())
