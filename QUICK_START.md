# Living Portraits - Quick Start Guide

## Current Status

Your system is currently generating GREETING animation clips. This process will take approximately 15-20 minutes.

## What's Being Generated

- 5 GREETING animation clips
- Each clip includes:
  - TTS audio file (.wav)
  - Animated video file (.mp4) with GFPGAN enhancement
  - Database entry linking everything together

## Once Generation Completes

### Step 1: Start the Flask API Server

```bash
cd C:\Users\danie\Projects\living-portraits\backend
..\backend\venv\Scripts\python app.py
```

The API will start on `http://localhost:5000`

### Step 2: Open the Frontend

Simply open this file in your web browser:
```
C:\Users\danie\Projects\living-portraits\frontend\index.html
```

Or use a local web server:
```bash
cd C:\Users\danie\Projects\living-portraits\frontend
python -m http.server 8000
```
Then visit: `http://localhost:8000`

### Step 3: Test the System

1. **Automatic Playback**: The portrait should start playing IDLE animations (if available) or show "No clips available"
2. **Manual Greeting**: Click the "GREETING" button to trigger a greeting animation
3. **Simulate Detection**: Click "Simulate Detection" to test the motion detection flow
4. **Check Activity Log**: See state transitions in the Activity panel

## Testing the GREETING Clips

Since we only generated GREETING clips, you can:

1. Open the frontend
2. Click the "GREETING" button in the Manual Controls section
3. The portrait should play one of the 5 greeting animations
4. After the greeting, it will try to transition to RETURNING (which doesn't exist yet), then back to IDLE

## Next Steps (Optional)

If everything works, you can generate the remaining animations:

```bash
cd C:\Users\danie\Projects\living-portraits\backend
..\backend\venv\Scripts\python generate_animations.py --portrait-id 1 --states IDLE NOTICING RETURNING --yes
```

This will take about 45-60 minutes and will give you the complete experience.

## Troubleshooting

### API Won't Start
- Check if port 5000 is already in use
- Make sure you're in the backend directory
- Check for errors in the console output

### Frontend Can't Connect
- Make sure Flask API is running on port 5000
- Check browser console for CORS errors
- Try using a web server instead of opening the HTML file directly

### Videos Won't Play
- Check that video files exist in: `C:\Users\danie\Projects\living-portraits\data\video_clips\`
- Verify clips are marked as generated in the database
- Check browser console for video loading errors

## File Locations

- **Generated Audio**: `data/audio_clips/`
- **Generated Videos**: `data/video_clips/`
- **Database**: `living_portraits.db` (in project root)
- **Source Photo**: `data/photos/DSC_7692.jpg`

## API Endpoints (for testing)

- Health check: `http://localhost:5000/api/health`
- Get current state: `http://localhost:5000/api/portraits/1/state`
- Get current clip: `http://localhost:5000/api/portraits/1/current-clip`
- Trigger greeting: `POST http://localhost:5000/api/portraits/1/transition` with body `{"to_state": "GREETING", "trigger": "MANUAL"}`

## What to Expect

With only GREETING clips generated:
- You can manually trigger greetings
- Rate limiting will prevent more than 5 greetings per hour
- Other states (IDLE, NOTICING, RETURNING) won't have animations yet
- The portrait will show "No clips available" for missing states

For the full experience, generate all states!

---

**Need Help?** Check the main guide: `LIVING_PORTRAITS_GUIDE.md`
