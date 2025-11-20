import sys
import os
print("Step 1: Imports starting...")
sys.path.append(os.path.dirname(__file__))

print("Step 2: Importing Database...")
from models.database import Database

print("Step 3: Importing AnimationGenerator...")
from services.animation_generator import AnimationGenerator

print("Step 4: Creating Database instance...")
db = Database()

print("Step 5: Creating AnimationGenerator instance...")
print("  (This may hang if pyttsx3.init() is problematic)")
generator = AnimationGenerator(db)

print("Step 6: SUCCESS - All initialized!")
