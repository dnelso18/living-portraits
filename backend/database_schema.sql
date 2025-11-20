-- Living Portraits Database Schema
-- SQLite database for managing portraits, animations, and states

-- Portraits table: Base portrait information
CREATE TABLE IF NOT EXISTS portraits (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    source_image_path TEXT NOT NULL,
    source_nobg_path TEXT, -- Source image with background removed
    description TEXT,
    personality TEXT, -- Personality traits
    mood TEXT DEFAULT 'neutral', -- Current mood
    scene_id INTEGER, -- Reference to the environment scene
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT 1,
    FOREIGN KEY (scene_id) REFERENCES scenes(id) ON DELETE SET NULL
);

-- Scenes table: Environmental backgrounds
CREATE TABLE IF NOT EXISTS scenes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    description TEXT NOT NULL, -- Text prompt used for generation
    image_path TEXT NOT NULL, -- Path to generated scene image
    thumbnail_path TEXT, -- Smaller preview image
    style TEXT DEFAULT 'photorealistic', -- Art style (photorealistic, artistic, anime, etc.)
    lighting TEXT, -- Lighting description (sunny, moody, dramatic, etc.)
    time_of_day TEXT, -- morning, afternoon, evening, night
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    metadata JSON -- Additional scene parameters
);

-- Animation clips: Individual animation segments
CREATE TABLE IF NOT EXISTS animation_clips (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    portrait_id INTEGER NOT NULL,
    clip_name TEXT NOT NULL,
    state_type TEXT NOT NULL, -- IDLE, NOTICING, GREETING, RETURNING
    audio_path TEXT NOT NULL,
    video_path TEXT,
    duration_seconds REAL NOT NULL,
    file_size_kb INTEGER,
    is_generated BOOLEAN DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    metadata JSON, -- Additional metadata (mood, activity, etc.)
    FOREIGN KEY (portrait_id) REFERENCES portraits(id) ON DELETE CASCADE
);

-- Animation sequences: Predefined sequences of clips
CREATE TABLE IF NOT EXISTS animation_sequences (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    portrait_id INTEGER NOT NULL,
    sequence_name TEXT NOT NULL,
    state_type TEXT NOT NULL,
    clip_ids TEXT NOT NULL, -- JSON array of clip IDs
    total_duration REAL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (portrait_id) REFERENCES portraits(id) ON DELETE CASCADE
);

-- State transitions: Rules for transitioning between states
CREATE TABLE IF NOT EXISTS state_transitions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    from_state TEXT NOT NULL,
    to_state TEXT NOT NULL,
    trigger_type TEXT NOT NULL, -- TIMER, MOTION_DETECTED, COMPLETED, RANDOM
    condition_data JSON, -- Additional conditions (probability, time range, etc.)
    priority INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Activity log: Track portrait state changes and activities
CREATE TABLE IF NOT EXISTS activity_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    portrait_id INTEGER NOT NULL,
    state TEXT NOT NULL,
    clip_id INTEGER,
    started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    ended_at TIMESTAMP,
    trigger_type TEXT,
    metadata JSON,
    FOREIGN KEY (portrait_id) REFERENCES portraits(id) ON DELETE CASCADE,
    FOREIGN KEY (clip_id) REFERENCES animation_clips(id) ON DELETE SET NULL
);

-- Webcam detection events
CREATE TABLE IF NOT EXISTS detection_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    detected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    confidence REAL,
    person_count INTEGER DEFAULT 1,
    triggered_state_change BOOLEAN DEFAULT 0,
    portrait_id INTEGER,
    FOREIGN KEY (portrait_id) REFERENCES portraits(id) ON DELETE SET NULL
);

-- Create indexes for performance
CREATE INDEX IF NOT EXISTS idx_portraits_scene ON portraits(scene_id);
CREATE INDEX IF NOT EXISTS idx_scenes_name ON scenes(name);
CREATE INDEX IF NOT EXISTS idx_clips_portrait ON animation_clips(portrait_id);
CREATE INDEX IF NOT EXISTS idx_clips_state ON animation_clips(state_type);
CREATE INDEX IF NOT EXISTS idx_sequences_portrait ON animation_sequences(portrait_id);
CREATE INDEX IF NOT EXISTS idx_log_portrait ON activity_log(portrait_id);
CREATE INDEX IF NOT EXISTS idx_log_started ON activity_log(started_at);
CREATE INDEX IF NOT EXISTS idx_detection_time ON detection_events(detected_at);

-- Insert default state transitions
INSERT INTO state_transitions (from_state, to_state, trigger_type, condition_data, priority) VALUES
    ('IDLE', 'NOTICING', 'MOTION_DETECTED', '{"min_confidence": 0.7}', 100),
    ('NOTICING', 'GREETING', 'COMPLETED', '{"delay_seconds": 0.5}', 90),
    ('GREETING', 'RETURNING', 'COMPLETED', '{}', 80),
    ('RETURNING', 'IDLE', 'COMPLETED', '{}', 70),
    ('IDLE', 'IDLE', 'TIMER', '{"min_seconds": 10, "max_seconds": 30}', 10);
