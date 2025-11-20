"""
Quick script to register the existing clip in the database
"""
import sys
import os
sys.path.append(os.path.dirname(__file__))

from models.database import Database

db = Database()

# Create portrait if not exists
portrait_id = db.create_portrait(
    name="Portrait 1",
    source_image_path=r"C:\Users\danie\Projects\living-portraits\data\photos\DSC_7692.jpg",
    description="First living portrait"
)

print(f"Portrait ID: {portrait_id}")

# Register the existing clip
clip_id = db.create_clip(
    portrait_id=portrait_id,
    clip_name="portrait_1_greeting_01_hello_1",
    state_type="GREETING",
    audio_path=r"C:\Users\danie\Projects\living-portraits\data\audio_clips\portrait_1_greeting_01_hello_1.wav",
    duration_seconds=4.0,
    metadata={"text": "Hello there! How are you today?", "animation_type": "hello_1"}
)

# Update with video path
video_path = r"C:\Users\danie\Projects\living-portraits\data\video_clips\portrait_1_greeting_01_hello_1.mp4"
file_size_kb = os.path.getsize(video_path) // 1024
db.update_clip_video(clip_id, video_path, file_size_kb)

print(f"Registered clip ID: {clip_id}")
print(f"Video: {video_path}")
print(f"Size: {file_size_kb}KB")
print("[OK] Clip registered successfully!")
