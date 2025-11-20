"""
Database models and initialization for Living Portraits
"""

import sqlite3
import json
import os
from datetime import datetime
from typing import Optional, List, Dict, Any
from contextlib import contextmanager

class Database:
    """Database manager for Living Portraits"""

    def __init__(self, db_path: str = None):
        if db_path is None:
            base_dir = os.path.dirname(os.path.dirname(__file__))
            db_path = os.path.join(base_dir, 'living_portraits.db')

        self.db_path = db_path
        self.init_database()

    @contextmanager
    def get_connection(self):
        """Context manager for database connections"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row  # Enable column access by name
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

    def init_database(self):
        """Initialize database with schema"""
        schema_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'database_schema.sql')

        with open(schema_path, 'r') as f:
            schema_sql = f.read()

        with self.get_connection() as conn:
            conn.executescript(schema_sql)

    # Portrait methods
    def create_portrait(self, name: str, source_image_path: str, description: str = None) -> int:
        """Create a new portrait"""
        with self.get_connection() as conn:
            cursor = conn.execute(
                "INSERT INTO portraits (name, source_image_path, description) VALUES (?, ?, ?)",
                (name, source_image_path, description)
            )
            return cursor.lastrowid

    def get_portrait(self, portrait_id: int) -> Optional[Dict]:
        """Get portrait by ID"""
        with self.get_connection() as conn:
            cursor = conn.execute("SELECT * FROM portraits WHERE id = ?", (portrait_id,))
            row = cursor.fetchone()
            return dict(row) if row else None

    def list_portraits(self, active_only: bool = True) -> List[Dict]:
        """List all portraits"""
        with self.get_connection() as conn:
            query = "SELECT * FROM portraits"
            if active_only:
                query += " WHERE is_active = 1"
            query += " ORDER BY created_at DESC"

            cursor = conn.execute(query)
            return [dict(row) for row in cursor.fetchall()]

    # Animation clip methods
    def create_clip(self, portrait_id: int, clip_name: str, state_type: str,
                    audio_path: str, duration_seconds: float, metadata: Dict = None) -> int:
        """Create animation clip"""
        with self.get_connection() as conn:
            cursor = conn.execute(
                """INSERT INTO animation_clips
                   (portrait_id, clip_name, state_type, audio_path, duration_seconds, metadata)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (portrait_id, clip_name, state_type, audio_path, duration_seconds,
                 json.dumps(metadata) if metadata else None)
            )
            return cursor.lastrowid

    def update_clip_video(self, clip_id: int, video_path: str, file_size_kb: int):
        """Update clip with generated video path"""
        with self.get_connection() as conn:
            conn.execute(
                """UPDATE animation_clips
                   SET video_path = ?, file_size_kb = ?, is_generated = 1
                   WHERE id = ?""",
                (video_path, file_size_kb, clip_id)
            )

    def get_clips_by_state(self, portrait_id: int, state_type: str,
                          generated_only: bool = True) -> List[Dict]:
        """Get animation clips for a specific state"""
        with self.get_connection() as conn:
            query = """SELECT * FROM animation_clips
                      WHERE portrait_id = ? AND state_type = ?"""
            params = [portrait_id, state_type]

            if generated_only:
                query += " AND is_generated = 1"

            cursor = conn.execute(query, params)
            rows = cursor.fetchall()

            result = []
            for row in rows:
                clip = dict(row)
                if clip['metadata']:
                    clip['metadata'] = json.loads(clip['metadata'])
                result.append(clip)

            return result

    def get_clip(self, clip_id: int) -> Optional[Dict]:
        """Get specific clip"""
        with self.get_connection() as conn:
            cursor = conn.execute("SELECT * FROM animation_clips WHERE id = ?", (clip_id,))
            row = cursor.fetchone()
            if row:
                clip = dict(row)
                if clip['metadata']:
                    clip['metadata'] = json.loads(clip['metadata'])
                return clip
            return None

    # Activity log methods
    def log_activity(self, portrait_id: int, state: str, clip_id: Optional[int] = None,
                    trigger_type: Optional[str] = None, metadata: Dict = None) -> int:
        """Log portrait activity"""
        with self.get_connection() as conn:
            cursor = conn.execute(
                """INSERT INTO activity_log
                   (portrait_id, state, clip_id, trigger_type, metadata)
                   VALUES (?, ?, ?, ?, ?)""",
                (portrait_id, state, clip_id, trigger_type,
                 json.dumps(metadata) if metadata else None)
            )
            return cursor.lastrowid

    def end_activity(self, activity_id: int):
        """Mark activity as ended"""
        with self.get_connection() as conn:
            conn.execute(
                "UPDATE activity_log SET ended_at = CURRENT_TIMESTAMP WHERE id = ?",
                (activity_id,)
            )

    def get_recent_activities(self, portrait_id: int, limit: int = 10) -> List[Dict]:
        """Get recent activity log"""
        with self.get_connection() as conn:
            cursor = conn.execute(
                """SELECT * FROM activity_log
                   WHERE portrait_id = ?
                   ORDER BY started_at DESC
                   LIMIT ?""",
                (portrait_id, limit)
            )
            rows = cursor.fetchall()

            result = []
            for row in rows:
                activity = dict(row)
                if activity['metadata']:
                    activity['metadata'] = json.loads(activity['metadata'])
                result.append(activity)

            return result

    # Detection event methods
    def log_detection(self, confidence: float, person_count: int = 1,
                     triggered_state_change: bool = False,
                     portrait_id: Optional[int] = None) -> int:
        """Log webcam detection event"""
        with self.get_connection() as conn:
            cursor = conn.execute(
                """INSERT INTO detection_events
                   (confidence, person_count, triggered_state_change, portrait_id)
                   VALUES (?, ?, ?, ?)""",
                (confidence, person_count, triggered_state_change, portrait_id)
            )
            return cursor.lastrowid

    def get_recent_detections(self, minutes: int = 60, min_confidence: float = 0.5) -> List[Dict]:
        """Get recent detection events"""
        with self.get_connection() as conn:
            cursor = conn.execute(
                """SELECT * FROM detection_events
                   WHERE detected_at >= datetime('now', '-' || ? || ' minutes')
                   AND confidence >= ?
                   ORDER BY detected_at DESC""",
                (minutes, min_confidence)
            )
            return [dict(row) for row in cursor.fetchall()]

    # State transition methods
    def get_transitions_from_state(self, from_state: str) -> List[Dict]:
        """Get all transitions from a given state"""
        with self.get_connection() as conn:
            cursor = conn.execute(
                """SELECT * FROM state_transitions
                   WHERE from_state = ?
                   ORDER BY priority DESC""",
                (from_state,)
            )
            rows = cursor.fetchall()

            result = []
            for row in rows:
                transition = dict(row)
                if transition['condition_data']:
                    transition['condition_data'] = json.loads(transition['condition_data'])
                result.append(transition)

            return result

    # Scene methods
    def create_scene(self, name: str, description: str, image_path: str,
                    thumbnail_path: Optional[str] = None, style: str = 'photorealistic',
                    lighting: Optional[str] = None, time_of_day: Optional[str] = None,
                    metadata: Dict = None) -> int:
        """Create a new scene"""
        with self.get_connection() as conn:
            cursor = conn.execute(
                """INSERT INTO scenes
                   (name, description, image_path, thumbnail_path, style, lighting, time_of_day, metadata)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (name, description, image_path, thumbnail_path, style, lighting, time_of_day,
                 json.dumps(metadata) if metadata else None)
            )
            return cursor.lastrowid

    def get_scene(self, scene_id: int) -> Optional[Dict]:
        """Get scene by ID"""
        with self.get_connection() as conn:
            cursor = conn.execute("SELECT * FROM scenes WHERE id = ?", (scene_id,))
            row = cursor.fetchone()
            if row:
                scene = dict(row)
                if scene['metadata']:
                    scene['metadata'] = json.loads(scene['metadata'])
                return scene
            return None

    def list_scenes(self, style: Optional[str] = None) -> List[Dict]:
        """List all scenes, optionally filtered by style"""
        with self.get_connection() as conn:
            if style:
                cursor = conn.execute(
                    "SELECT * FROM scenes WHERE style = ? ORDER BY created_at DESC",
                    (style,)
                )
            else:
                cursor = conn.execute("SELECT * FROM scenes ORDER BY created_at DESC")

            rows = cursor.fetchall()
            result = []
            for row in rows:
                scene = dict(row)
                if scene['metadata']:
                    scene['metadata'] = json.loads(scene['metadata'])
                result.append(scene)

            return result

    def update_portrait_scene(self, portrait_id: int, scene_id: Optional[int]):
        """Update portrait's associated scene"""
        with self.get_connection() as conn:
            conn.execute(
                "UPDATE portraits SET scene_id = ? WHERE id = ?",
                (scene_id, portrait_id)
            )

    def update_portrait_nobg(self, portrait_id: int, nobg_path: str):
        """Update portrait with no-background image path"""
        with self.get_connection() as conn:
            conn.execute(
                "UPDATE portraits SET source_nobg_path = ? WHERE id = ?",
                (nobg_path, portrait_id)
            )

    def update_portrait_attributes(self, portrait_id: int, personality: Optional[str] = None,
                                   mood: Optional[str] = None):
        """Update portrait personality and mood"""
        with self.get_connection() as conn:
            if personality is not None:
                conn.execute(
                    "UPDATE portraits SET personality = ? WHERE id = ?",
                    (personality, portrait_id)
                )
            if mood is not None:
                conn.execute(
                    "UPDATE portraits SET mood = ? WHERE id = ?",
                    (mood, portrait_id)
                )

    def delete_scene(self, scene_id: int):
        """Delete a scene"""
        with self.get_connection() as conn:
            # First, clear scene_id from any portraits using it
            conn.execute(
                "UPDATE portraits SET scene_id = NULL WHERE scene_id = ?",
                (scene_id,)
            )
            # Then delete the scene
            conn.execute("DELETE FROM scenes WHERE id = ?", (scene_id,))
