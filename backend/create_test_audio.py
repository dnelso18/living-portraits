"""
Create a simple test audio file for SadTalker testing
"""
import os

def create_test_audio():
    """Create a test audio file using Windows TTS"""
    print("Creating test audio file...")

    # Try using pyttsx3 (cross-platform TTS)
    try:
        import pyttsx3

        # Initialize the TTS engine
        engine = pyttsx3.init()

        # Set properties
        engine.setProperty('rate', 150)  # Speed of speech
        engine.setProperty('volume', 0.9)  # Volume level

        # Text to speak
        text = "Hello! This is a test of the SadTalker video generation system. I hope this works perfectly with your portrait image."

        # Save to file
        output_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'test_audio.wav')
        output_path = os.path.abspath(output_path)

        print(f"Generating speech: '{text}'")
        engine.save_to_file(text, output_path)
        engine.runAndWait()

        print(f"\n[SUCCESS] Audio file created at: {output_path}")
        print(f"Duration: ~{len(text.split())/2.5:.1f} seconds")
        return output_path

    except ImportError:
        print("\n[INFO] pyttsx3 not installed. Installing it now...")
        import subprocess
        import sys

        # Install pyttsx3
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', 'pyttsx3'])

        print("\n[SUCCESS] pyttsx3 installed! Please run this script again.")
        return None

    except Exception as e:
        print(f"\n[ERROR] Failed to create audio: {e}")
        print("\nAlternative: You can download a sample audio file or record your own speech.")
        return None

if __name__ == "__main__":
    create_test_audio()
