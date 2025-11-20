# Living Portraits System - Complete Guide

## 🎨 Overview

The Living Portraits system creates AI-powered animated portraits that continuously display life-like behavior and respond to human presence through webcam detection.

### Key Features

- **State-Based Animation**: Portraits transition between states (IDLE, NOTICING, GREETING, RETURNING)
- **Continuous Display**: Never stops - always shows natural activities
- **Motion Detection**: Responds to people detected via webcam
- **GPU-Accelerated**: Uses NVIDIA GPU for fast video generation
- **Modular Architecture**: Clean separation of state machine, database, and rendering

## 📁 System Architecture

```
living-portraits/
├── backend/
│   ├── app.py                    # Flask API server
│   ├── setup_system.py           # Initial setup script
│   ├── generate_animations.py   # Animation pre-generation
│   ├── database_schema.sql      # SQLite schema
│   ├── config/
│   │   └── state_config.py      # State machine configuration
│   ├── controllers/
│   │   └── state_machine.py     # State transition logic
│   ├── models/
│   │   └── database.py          # Database ORM
│   └── services/
│       └── animation_generator.py  # SadTalker integration
├── frontend/
│   ├── index.html               # Web interface
│   └── app.js                   # Frontend logic
├── models/
│   └── SadTalker/              # AI model (already installed)
├── data/
│   ├── photos/                  # Source portrait images
│   ├── audio_clips/            # Generated TTS audio
│   ├── video_clips/            # Generated videos
│   └── generated/              # SadTalker output
└── living_portraits.db          # SQLite database

```

## 🔄 State Machine

### States

1. **IDLE** (10-60s)
   - Natural activities: reading, writing, thinking
   - Loops continuously
   - Most common state

2. **NOTICING** (1-3s)
   - Quick acknowledgment of detected person
   - Looking up, making eye contact
   - Transitions automatically to GREETING

3. **GREETING** (3-10s)
   - Active greeting with speech
   - "Hello there!", "Welcome!", etc.
   - Rate-limited (max 5/hour)
   - Transitions to RETURNING

4. **RETURNING** (2-5s)
   - Smooth transition back to idle
   - "Back to work...", etc.
   - Transitions to IDLE

5. **SLEEPING** (30-300s, optional)
   - Low-activity state during long periods of no detection
   - Minimal movement, eyes closed

### Transitions

```
IDLE --> (motion detected) --> NOTICING --> (auto) --> GREETING --> (auto) --> RETURNING --> (auto) --> IDLE
  |                                                                                                      ^
  +--> (long idle) --> SLEEPING --------------------------------------------------------> (motion) ----+
```

## 🗄️ Database Schema

### Tables

- **portraits**: Base portrait information
- **animation_clips**: Individual video/audio clips
- **animation_sequences**: Predefined clip sequences
- **state_transitions**: Transition rules
- **activity_log**: State change history
- **detection_events**: Webcam detection log

### Key Fields

```sql
animation_clips:
  - portrait_id (FK)
  - state_type (IDLE, NOTICING, GREETING, RETURNING)
  - video_path (generated .mp4 file)
  - audio_path (TTS .wav file)
  - duration_seconds
  - is_generated (ready to use?)
```

## 🚀 Setup Instructions

### 1. Initial Setup

```bash
# Navigate to backend
cd living-portraits/backend

# Run setup script
python setup_system.py
```

This will:
- Initialize SQLite database
- Create tables and indexes
- Register your portrait image
- Check generation status

### 2. Generate Animations

**⚠ WARNING**: This takes 1-2 hours! Each clip takes ~2-3 minutes to render with GPU.

```bash
# Generate all animations for portrait ID 1
python generate_animations.py --portrait-id 1

# Generate only specific states
python generate_animations.py --portrait-id 1 --states IDLE GREETING
```

**What gets generated:**

- **IDLE**: 6 clips (reading, writing, thinking, etc.)
- **NOTICING**: 4 clips (looking up, turning head, etc.)
- **GREETING**: 5 clips (various greetings)
- **RETURNING**: 3 clips (settling back)

**Total**: ~18 video clips = ~54-90 minutes generation time

### 3. Start the API Server

```bash
# Start Flask backend
python app.py
```

The API will be available at `http://localhost:5000`

### 4. Open the Frontend

```bash
# Simply open in browser
living-portraits/frontend/index.html
```

Or use a local web server:

```bash
# Using Python
cd living-portraits/frontend
python -m http.server 8000

# Then visit: http://localhost:8000
```

## 🎮 Usage

### Web Interface

The frontend provides:

1. **Portrait Display**: Continuously playing current animation
2. **State Info**: Current state, duration, clip name
3. **Manual Controls**: Force transitions (for testing)
4. **Webcam Panel**: Enable motion detection
5. **Activity Log**: Recent state changes

### Manual State Transitions

```javascript
// Trigger state change via API
POST http://localhost:5000/api/portraits/1/transition
{
    "to_state": "GREETING",
    "trigger": "MANUAL"
}
```

### Motion Detection

```javascript
// Trigger detection event
POST http://localhost:5000/api/detection/motion
{
    "portrait_id": 1,
    "confidence": 0.9,
    "person_count": 1
}
```

## 📡 API Endpoints

### Portraits

- `GET /api/portraits` - List all portraits
- `POST /api/portraits` - Create new portrait
- `GET /api/portraits/:id` - Get portrait details
- `GET /api/portraits/:id/generation-status` - Check animation status

### State Management

- `GET /api/portraits/:id/state` - Get current state
- `GET /api/portraits/:id/current-clip` - Get clip to play
- `POST /api/portraits/:id/transition` - Trigger state change

### Detection

- `POST /api/detection/motion` - Report motion detected
- `GET /api/detection/recent` - Get recent detections

### Videos

- `GET /api/video/:clip_id` - Stream video file

### Activity

- `GET /api/portraits/:id/activity` - Get activity log

## 🔧 Configuration

### State Configuration

Edit `backend/config/state_config.py`:

```python
# Adjust state durations
STATE_CONFIGS = {
    PortraitState.IDLE: StateConfig(
        min_duration=10.0,    # Minimum time in state
        max_duration=60.0,    # Maximum time in state
        ...
    )
}

# Adjust transition rules
TRANSITION_RULES = [
    TransitionRule(
        from_state=PortraitState.IDLE,
        to_state=PortraitState.NOTICING,
        trigger=TriggerType.MOTION_DETECTED,
        priority=100,
        conditions={"min_confidence": 0.7}  # Detection threshold
    )
]

# Adjust greeting rate limit
SETTINGS = {
    "max_greeting_per_hour": 5,  # Limit greetings
    "detection_cooldown_seconds": 30,
}
```

### Animation Library

Edit `backend/config/state_config.py`:

```python
# Add new IDLE animations
IDLE_ANIMATIONS = [
    {"name": "reading_book", "text": "Hmm, interesting...", "duration": 8.0},
    {"name": "your_new_animation", "text": "Custom text", "duration": 7.0},
    ...
]
```

Then regenerate animations.

## 🐛 Troubleshooting

### No Videos Playing

**Problem**: Frontend shows "No clips available"

**Solutions**:
1. Check generation status: `python setup_system.py`
2. Generate animations: `python generate_animations.py --portrait-id 1`
3. Verify API is running: `http://localhost:5000/api/health`

### State Not Changing

**Problem**: Portrait stuck in IDLE

**Solutions**:
1. Check state duration hasn't exceeded max
2. Use manual transition to force change
3. Check transition rules in state_config.py

### Webcam Detection Not Working

**Problem**: No detections triggering

**Solutions**:
1. Use "Simulate Detection" button to test
2. Lower detection confidence threshold in config
3. Check detection cooldown isn't blocking

### Video Generation Fails

**Problem**: Clips show as "pending"

**Solutions**:
1. Verify ffmpeg is in PATH
2. Check GPU is available: Check logs during generation
3. Ensure portrait image exists
4. Review SadTalker logs in console

## 🎯 Next Steps & Enhancements

### Immediate Improvements

1. **Real Webcam Detection**: Integrate face detection library (face-api.js, MediaPipe)
2. **More Animations**: Add more varied idle activities
3. **Personality System**: Different greeting styles per portrait
4. **Time-Aware**: Different behaviors for morning/afternoon/evening

### Advanced Features

1. **Multi-Portrait Support**: Switch between multiple portraits
2. **Conversation Mode**: Respond to speech/text input
3. **Emotion Detection**: React to detected emotions
4. **Learning System**: Adapt behavior based on interaction patterns

### Performance Optimizations

1. **Clip Caching**: Pre-load next likely clips
2. **Lazy Generation**: Generate clips on-demand
3. **Compression**: Optimize video file sizes
4. **Batch Processing**: Generate multiple clips in parallel

## 📊 System Requirements

### Minimum

- **GPU**: NVIDIA GTX 1050 Ti (4GB VRAM)
- **RAM**: 8GB
- **Storage**: 5GB for animations
- **OS**: Windows 10/11

### Recommended

- **GPU**: NVIDIA RTX 3060 or better
- **RAM**: 16GB
- **Storage**: 10GB+ for multiple portraits
- **OS**: Windows 11

## 📝 Key Design Decisions

### Why Pre-Generation?

- **Instant Playback**: No wait time for users
- **Consistent Quality**: All clips enhanced with GFPGAN
- **Predictable Performance**: No GPU load during runtime
- **Offline Capable**: Works without SadTalker after generation

### Why State Machine?

- **Predictable Behavior**: Clear rules for transitions
- **Easy to Extend**: Add new states easily
- **Debug-Friendly**: Track state history
- **Rate-Limiting**: Prevent annoying repetition

### Why SQLite?

- **Simple Setup**: No server required
- **Portable**: Single file database
- **Fast**: Sufficient for this use case
- **Easy Backup**: Copy one file

## 🤝 Contributing

To add new features:

1. **New State**: Edit `state_config.py`, add to `PortraitState` enum
2. **New Animation**: Add to `STATE_ANIMATION_LIBRARY`, regenerate
3. **New Transition**: Add to `TRANSITION_RULES`
4. **New API Endpoint**: Add to `app.py`, update frontend

## 📄 License

This system integrates:
- SadTalker (Apache 2.0)
- PyTorch (BSD)
- Flask (BSD)
- Your custom code (choose your license)

---

**Made with ❤️ using AI and GPUs**
