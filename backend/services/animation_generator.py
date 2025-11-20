"""
Animation Generator Service
Pre-generates animation clips using SadTalker for all portrait states
"""

import os
import sys
import subprocess
import tempfile
from pathlib import Path
from typing import Dict, List, Optional
import pyttsx3

sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from models.database import Database
from config.state_config import STATE_ANIMATION_LIBRARY, PortraitState

class AnimationGenerator:
    """Generates animation clips for portraits"""

    def __init__(self, db: Database = None):
        self.db = db or Database()
        self.project_root = Path(__file__).parent.parent.parent
        self.sadtalker_path = self.project_root / "models" / "SadTalker"
        self.python_exe = self.project_root / "backend" / "venv" / "Scripts" / "python.exe"
        self.data_path = self.project_root / "data"
        self.audio_path = self.data_path / "audio_clips"
        self.video_path = self.data_path / "video_clips"

        # Create directories
        self.audio_path.mkdir(parents=True, exist_ok=True)
        self.video_path.mkdir(parents=True, exist_ok=True)

        # TTS engine (lazy initialization)
        self.tts_engine = None

    def generate_audio_clip(self, text: str, output_filename: str) -> str:
        """
        Generate audio from text using TTS
        Returns path to generated audio file
        """
        output_path = self.audio_path / output_filename

        if text.strip():
            # Initialize TTS engine if not already done (lazy initialization)
            if self.tts_engine is None:
                self.tts_engine = pyttsx3.init()
                self.tts_engine.setProperty('rate', 150)
                self.tts_engine.setProperty('volume', 0.9)

            # Generate speech audio
            self.tts_engine.save_to_file(text, str(output_path))
            self.tts_engine.runAndWait()
        else:
            # Generate silent audio for non-verbal animations
            duration_seconds = 3.0  # Default silent duration
            self._generate_silent_audio(str(output_path), duration_seconds)

        print(f"[Generator] Created audio: {output_filename}")
        return str(output_path)

    def _generate_silent_audio(self, output_path: str, duration: float):
        """Generate silent audio file"""
        # Use ffmpeg to create silent audio
        ffmpeg_path = r"C:\ffmpeg-8.0-essentials_build\bin\ffmpeg.exe"

        if os.path.exists(ffmpeg_path):
            cmd = [
                ffmpeg_path,
                '-f', 'lavfi',
                '-i', f'anullsrc=r=16000:cl=mono',
                '-t', str(duration),
                '-y',
                output_path
            ]
            subprocess.run(cmd, capture_output=True, check=True)
        else:
            print(f"[Generator] Warning: ffmpeg not found, skipping silent audio generation")

    def generate_video_clip(self, portrait_image_path: str, audio_path: str,
                           output_filename: str, enhancer: bool = True) -> Optional[str]:
        """
        Generate video using SadTalker
        Returns path to generated video file or None if failed
        """
        output_dir = self.video_path / Path(output_filename).stem
        output_dir.mkdir(parents=True, exist_ok=True)

        # Build SadTalker command
        cmd = [
            str(self.python_exe),
            str(self.sadtalker_path / "inference.py"),
            "--driven_audio", audio_path,
            "--source_image", portrait_image_path,
            "--result_dir", str(output_dir),
        ]

        if enhancer:
            cmd.append("--enhancer")
            cmd.append("gfpgan")

        try:
            print(f"[Generator] Generating video: {output_filename}")
            print(f"[Generator] Command: {' '.join(cmd)}")

            # Run SadTalker
            result = subprocess.run(
                cmd,
                cwd=str(self.sadtalker_path),
                capture_output=True,
                text=True,
                timeout=600  # 10 minute timeout
            )

            if result.returncode != 0:
                print(f"[Generator] Error generating video: {result.stderr}")
                return None

            # Find generated video file
            generated_files = list(output_dir.glob("**/*.mp4"))
            if generated_files:
                # Move to final location
                final_path = self.video_path / output_filename
                import shutil
                shutil.move(str(generated_files[0]), str(final_path))

                print(f"[Generator] Video generated: {output_filename}")
                return str(final_path)
            else:
                print(f"[Generator] No video file found in {output_dir}")
                return None

        except subprocess.TimeoutExpired:
            print(f"[Generator] Timeout generating video for {output_filename}")
            return None
        except Exception as e:
            print(f"[Generator] Exception generating video: {e}")
            return None

    def pre_generate_portrait_animations(self, portrait_id: int,
                                        states_to_generate: List[PortraitState] = None) -> Dict:
        """
        Pre-generate all animation clips for a portrait
        Returns summary of generated clips
        """
        # Get portrait info
        portrait = self.db.get_portrait(portrait_id)
        if not portrait:
            raise ValueError(f"Portrait {portrait_id} not found")

        portrait_name = portrait['name'].replace(' ', '_').lower()
        source_image = portrait['source_image_path']

        if not os.path.exists(source_image):
            raise FileNotFoundError(f"Portrait image not found: {source_image}")

        # Determine which states to generate
        if states_to_generate is None:
            states_to_generate = [
                PortraitState.IDLE,
                PortraitState.NOTICING,
                PortraitState.GREETING,
                PortraitState.RETURNING
            ]

        summary = {
            'portrait_id': portrait_id,
            'portrait_name': portrait_name,
            'total_clips': 0,
            'successful': 0,
            'failed': 0,
            'clips': []
        }

        for state in states_to_generate:
            if state not in STATE_ANIMATION_LIBRARY:
                continue

            animations = STATE_ANIMATION_LIBRARY[state]
            print(f"\n[Generator] Generating {len(animations)} clips for state: {state.value}")

            for idx, anim_data in enumerate(animations):
                clip_name = f"{portrait_name}_{state.value.lower()}_{idx+1:02d}_{anim_data['name']}"
                summary['total_clips'] += 1

                try:
                    # Generate audio
                    audio_filename = f"{clip_name}.wav"
                    audio_path = self.generate_audio_clip(anim_data['text'], audio_filename)

                    # Create clip entry in database
                    clip_id = self.db.create_clip(
                        portrait_id=portrait_id,
                        clip_name=clip_name,
                        state_type=state.value,
                        audio_path=audio_path,
                        duration_seconds=anim_data['duration'],
                        metadata={
                            'text': anim_data['text'],
                            'animation_type': anim_data['name']
                        }
                    )

                    # Generate video
                    video_filename = f"{clip_name}.mp4"
                    video_path = self.generate_video_clip(
                        portrait_image_path=source_image,
                        audio_path=audio_path,
                        output_filename=video_filename,
                        enhancer=True
                    )

                    if video_path and os.path.exists(video_path):
                        # Update database with video path
                        file_size_kb = os.path.getsize(video_path) // 1024
                        self.db.update_clip_video(clip_id, video_path, file_size_kb)

                        summary['successful'] += 1
                        summary['clips'].append({
                            'clip_id': clip_id,
                            'name': clip_name,
                            'state': state.value,
                            'status': 'success'
                        })
                        print(f"[Generator] [OK] Generated: {clip_name}")
                    else:
                        summary['failed'] += 1
                        summary['clips'].append({
                            'clip_id': clip_id,
                            'name': clip_name,
                            'state': state.value,
                            'status': 'failed - video generation'
                        })
                        print(f"[Generator] [FAIL] Failed: {clip_name}")

                except Exception as e:
                    summary['failed'] += 1
                    summary['clips'].append({
                        'name': clip_name,
                        'state': state.value,
                        'status': f'failed - {str(e)}'
                    })
                    print(f"[Generator] [ERROR] Error generating {clip_name}: {e}")

        print(f"\n[Generator] Generation complete:")
        print(f"  Total: {summary['total_clips']}")
        print(f"  Successful: {summary['successful']}")
        print(f"  Failed: {summary['failed']}")

        return summary

    def get_generation_status(self, portrait_id: int) -> Dict:
        """Get status of generated animations for a portrait"""
        portrait = self.db.get_portrait(portrait_id)
        if not portrait:
            return {'error': 'Portrait not found'}

        status = {
            'portrait_id': portrait_id,
            'portrait_name': portrait['name'],
            'states': {}
        }

        for state in PortraitState:
            clips = self.db.get_clips_by_state(
                portrait_id=portrait_id,
                state_type=state.value,
                generated_only=False
            )

            total_clips = len(clips)
            generated_clips = len([c for c in clips if c['is_generated']])

            status['states'][state.value] = {
                'total': total_clips,
                'generated': generated_clips,
                'pending': total_clips - generated_clips,
                'ready': generated_clips > 0
            }

        return status
