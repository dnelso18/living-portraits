# Living Portraits API Documentation

## Overview

The Living Portraits API provides endpoints for creating interactive, animated portraits with environmental context. The system includes scene generation using Stable Diffusion, background removal, compositing, and state-based animation playback.

**Base URL**: `http://localhost:5000/api`

## Table of Contents

1. [Portrait Management](#portrait-management)
2. [Scene Management](#scene-management)
3. [Background Processing](#background-processing)
4. [Animation Generation](#animation-generation)
5. [State Machine](#state-machine)
6. [Motion Detection](#motion-detection)
7. [Activity Logging](#activity-logging)

---

## Portrait Management

### List All Portraits

Get a list of all active portraits.

**Endpoint**: `GET /portraits`

**Response**:
```json
{
  "success": true,
  "portraits": [
    {
      "id": 1,
      "name": "Portrait Name",
      "source_image_path": "/path/to/image.jpg",
      "source_nobg_path": "/path/to/image_nobg.png",
      "description": "Portrait description",
      "personality": "Friendly and welcoming",
      "mood": "happy",
      "scene_id": 1,
      "created_at": "2025-01-01 12:00:00",
      "is_active": 1
    }
  ]
}
```

### Get Portrait Details

Get detailed information about a specific portrait.

**Endpoint**: `GET /portraits/<portrait_id>`

**Parameters**:
- `portrait_id` (integer, path): ID of the portrait

**Response**:
```json
{
  "success": true,
  "portrait": {
    "id": 1,
    "name": "Portrait Name",
    "source_image_path": "/path/to/image.jpg",
    "source_nobg_path": "/path/to/image_nobg.png",
    "description": "Portrait description",
    "personality": "Friendly and welcoming",
    "mood": "happy",
    "scene_id": 1,
    "created_at": "2025-01-01 12:00:00",
    "is_active": 1
  }
}
```

### Create Portrait

Create a new portrait with optional scene generation and background removal.

**Endpoint**: `POST /portraits`

**Request Body**:
```json
{
  "name": "Medieval Knight",
  "source_image_path": "/path/to/photo.jpg",
  "description": "Portrait of a knight",
  "personality": "Noble and brave",
  "mood": "determined",
  "scene_id": 1,
  "scene_description": "medieval castle interior with stone walls and torches",
  "scene_style": "photorealistic",
  "scene_lighting": "dramatic",
  "scene_time_of_day": "evening",
  "remove_background": true
}
```

**Parameters**:
- `name` (string, required): Name of the portrait
- `source_image_path` (string, required): Path to the source image
- `description` (string, optional): Description of the portrait
- `personality` (string, optional): Personality traits
- `mood` (string, optional): Current mood
- `scene_id` (integer, optional): ID of existing scene to use
- `scene_description` (string, optional): Generate new scene from this description
- `scene_style` (string, optional): Style for scene generation (default: "photorealistic")
  - Options: "photorealistic", "artistic", "anime", "cinematic", "fantasy"
- `scene_lighting` (string, optional): Lighting type (default: "natural")
  - Options: "natural", "dramatic", "moody", "sunny", "soft", "golden_hour"
- `scene_time_of_day` (string, optional): Time of day (default: "afternoon")
  - Options: "morning", "afternoon", "evening", "night"
- `remove_background` (boolean, optional): Remove background from portrait (default: false)

**Response**:
```json
{
  "success": true,
  "portrait_id": 1,
  "scene_id": 1,
  "scene_path": "/path/to/scene.png",
  "nobg_path": "/path/to/portrait_nobg.png"
}
```

### Update Portrait Attributes

Update personality and mood of a portrait.

**Endpoint**: `PUT /portraits/<portrait_id>/update-attributes`

**Request Body**:
```json
{
  "personality": "Noble and brave",
  "mood": "determined"
}
```

**Response**:
```json
{
  "success": true,
  "message": "Portrait attributes updated"
}
```

### Update Portrait Scene

Associate a portrait with a scene.

**Endpoint**: `PUT /portraits/<portrait_id>/update-scene`

**Request Body**:
```json
{
  "scene_id": 1
}
```

**Parameters**:
- `scene_id` (integer, nullable): ID of scene to associate (null to clear scene)

**Response**:
```json
{
  "success": true,
  "message": "Portrait scene updated"
}
```

---

## Scene Management

### List All Scenes

Get a list of all scenes, optionally filtered by style.

**Endpoint**: `GET /scenes`

**Query Parameters**:
- `style` (string, optional): Filter by style (e.g., "photorealistic", "artistic")

**Response**:
```json
{
  "success": true,
  "scenes": [
    {
      "id": 1,
      "name": "Medieval Castle",
      "description": "medieval castle interior with stone walls and torches",
      "image_path": "/path/to/scene.png",
      "thumbnail_path": "/path/to/scene_thumb.png",
      "style": "photorealistic",
      "lighting": "dramatic",
      "time_of_day": "evening",
      "created_at": "2025-01-01 12:00:00",
      "metadata": {}
    }
  ]
}
```

### Get Scene Details

Get detailed information about a specific scene.

**Endpoint**: `GET /scenes/<scene_id>`

**Parameters**:
- `scene_id` (integer, path): ID of the scene

**Response**:
```json
{
  "success": true,
  "scene": {
    "id": 1,
    "name": "Medieval Castle",
    "description": "medieval castle interior with stone walls and torches",
    "image_path": "/path/to/scene.png",
    "thumbnail_path": "/path/to/scene_thumb.png",
    "style": "photorealistic",
    "lighting": "dramatic",
    "time_of_day": "evening",
    "created_at": "2025-01-01 12:00:00",
    "metadata": {}
  }
}
```

### Generate Scene

Generate a new scene from a text description using Stable Diffusion.

**Endpoint**: `POST /scenes/generate`

**Request Body**:
```json
{
  "name": "medieval_castle",
  "description": "medieval castle interior with stone walls and torches",
  "style": "photorealistic",
  "lighting": "dramatic",
  "time_of_day": "evening",
  "width": 1024,
  "height": 768,
  "num_inference_steps": 30,
  "guidance_scale": 7.5,
  "seed": 42,
  "metadata": {}
}
```

**Parameters**:
- `name` (string, required): Name for the scene
- `description` (string, required): Text description of the scene
- `style` (string, optional): Art style (default: "photorealistic")
  - Options: "photorealistic", "artistic", "anime", "cinematic", "fantasy"
- `lighting` (string, optional): Lighting type (default: "natural")
  - Options: "natural", "dramatic", "moody", "sunny", "soft", "golden_hour"
- `time_of_day` (string, optional): Time of day (default: "afternoon")
  - Options: "morning", "afternoon", "evening", "night"
- `width` (integer, optional): Image width in pixels (default: 1024)
- `height` (integer, optional): Image height in pixels (default: 768)
- `num_inference_steps` (integer, optional): Number of denoising steps (default: 30)
  - Higher values = better quality but slower
- `guidance_scale` (float, optional): How closely to follow the prompt (default: 7.5)
- `seed` (integer, optional): Random seed for reproducibility
- `metadata` (object, optional): Additional metadata

**Response**:
```json
{
  "success": true,
  "scene_id": 1,
  "image_path": "/path/to/scene.png",
  "thumbnail_path": "/path/to/scene_thumb.png"
}
```

**Note**: This endpoint may take 30-60 seconds to complete as it generates the scene using Stable Diffusion.

### Delete Scene

Delete a scene and remove it from any associated portraits.

**Endpoint**: `DELETE /scenes/<scene_id>`

**Parameters**:
- `scene_id` (integer, path): ID of the scene to delete

**Response**:
```json
{
  "success": true,
  "message": "Scene deleted successfully"
}
```

---

## Background Processing

### Remove Background

Remove background from a portrait image, creating a transparent PNG.

**Endpoint**: `POST /portraits/remove-background`

**Request Body**:
```json
{
  "image_path": "/path/to/portrait.jpg",
  "alpha_matting": true,
  "alpha_matting_foreground_threshold": 240,
  "alpha_matting_background_threshold": 10
}
```

**Parameters**:
- `image_path` (string, required): Path to the portrait image
- `alpha_matting` (boolean, optional): Use alpha matting for better edges (default: true)
- `alpha_matting_foreground_threshold` (integer, optional): Foreground threshold (default: 240)
- `alpha_matting_background_threshold` (integer, optional): Background threshold (default: 10)

**Response**:
```json
{
  "success": true,
  "nobg_path": "/path/to/portrait_nobg.png"
}
```

### Composite Portrait

Composite a portrait with transparent background onto a scene background.

**Endpoint**: `POST /portraits/composite`

**Request Body**:
```json
{
  "portrait_path": "/path/to/portrait_nobg.png",
  "scene_path": "/path/to/scene.png",
  "portrait_scale": 0.8,
  "position": [0.5, 0.5],
  "match_lighting": true,
  "add_shadow": true
}
```

**Parameters**:
- `portrait_path` (string, required): Path to portrait with transparent background (RGBA PNG)
- `scene_path` (string, required): Path to scene background image
- `portrait_scale` (float, optional): Scale factor for portrait (default: 0.8)
  - Value between 0.0 and 1.0
- `position` (array, optional): Normalized position [x, y] (default: [0.5, 0.5])
  - Each value between 0.0 (left/top) and 1.0 (right/bottom)
  - [0.5, 0.5] = center
- `match_lighting` (boolean, optional): Match portrait lighting to scene (default: true)
- `add_shadow` (boolean, optional): Add soft shadow behind portrait (default: true)

**Response**:
```json
{
  "success": true,
  "composite_path": "/path/to/composite.png"
}
```

---

## Animation Generation

### Generate Animations

Pre-generate all animations for a portrait for specific states.

**Endpoint**: `POST /portraits/<portrait_id>/generate`

**Parameters**:
- `portrait_id` (integer, path): ID of the portrait

**Request Body**:
```json
{
  "states": ["IDLE", "GREETING", "NOTICING"]
}
```

**Parameters**:
- `states` (array, optional): List of state names to generate (if omitted, generates all)
  - Options: "IDLE", "NOTICING", "GREETING", "RETURNING"

**Response**:
```json
{
  "success": true,
  "summary": {
    "generated": 5,
    "failed": 0,
    "total_duration": 30.5
  }
}
```

**Note**: This endpoint may take several minutes to complete depending on the number of animations.

### Get Generation Status

Get the status of animation generation for a portrait.

**Endpoint**: `GET /portraits/<portrait_id>/generation-status`

**Response**:
```json
{
  "success": true,
  "status": {
    "total_clips": 10,
    "generated_clips": 5,
    "pending_clips": 5,
    "completion_percentage": 50.0
  }
}
```

---

## State Machine

### Get Current State

Get the current state of a portrait's state machine.

**Endpoint**: `GET /portraits/<portrait_id>/state`

**Response**:
```json
{
  "success": true,
  "state": {
    "current_state": "IDLE",
    "duration": 15.5,
    "last_transition": "2025-01-01 12:00:00"
  }
}
```

### Get Current Animation Clip

Get the current animation clip that should be playing for a portrait.

**Endpoint**: `GET /portraits/<portrait_id>/current-clip`

**Response**:
```json
{
  "success": true,
  "clip": {
    "id": 1,
    "clip_name": "idle_01",
    "state_type": "IDLE",
    "video_path": "/path/to/video.mp4",
    "audio_path": "/path/to/audio.wav",
    "duration_seconds": 5.2,
    "metadata": {}
  },
  "state": "IDLE"
}
```

### Trigger State Transition

Manually trigger a state transition for a portrait.

**Endpoint**: `POST /portraits/<portrait_id>/transition`

**Request Body**:
```json
{
  "to_state": "GREETING",
  "trigger": "MANUAL"
}
```

**Parameters**:
- `to_state` (string, required): Target state
  - Options: "IDLE", "NOTICING", "GREETING", "RETURNING"
- `trigger` (string, optional): Trigger type (default: "MANUAL")
  - Options: "MANUAL", "MOTION_DETECTED", "TIMER", "COMPLETED"

**Response**:
```json
{
  "success": true,
  "current_state": "GREETING"
}
```

---

## Motion Detection

### Report Motion Detection

Report a motion detection event, potentially triggering a state change.

**Endpoint**: `POST /detection/motion`

**Request Body**:
```json
{
  "portrait_id": 1,
  "confidence": 0.85,
  "person_count": 1
}
```

**Parameters**:
- `portrait_id` (integer, optional): ID of the portrait (default: 1)
- `confidence` (float, optional): Detection confidence (default: 0.8)
- `person_count` (integer, optional): Number of people detected (default: 1)

**Response**:
```json
{
  "success": true,
  "state_changed": true,
  "current_state": "NOTICING"
}
```

### Get Recent Detections

Get recent motion detection events.

**Endpoint**: `GET /detection/recent`

**Query Parameters**:
- `minutes` (integer, optional): Look back this many minutes (default: 60)
- `min_confidence` (float, optional): Minimum confidence threshold (default: 0.5)

**Response**:
```json
{
  "success": true,
  "detections": [
    {
      "id": 1,
      "detected_at": "2025-01-01 12:00:00",
      "confidence": 0.85,
      "person_count": 1,
      "triggered_state_change": true,
      "portrait_id": 1
    }
  ]
}
```

---

## Activity Logging

### Get Activity Log

Get recent activity log for a portrait.

**Endpoint**: `GET /portraits/<portrait_id>/activity`

**Query Parameters**:
- `limit` (integer, optional): Maximum number of activities to return (default: 10)

**Response**:
```json
{
  "success": true,
  "activities": [
    {
      "id": 1,
      "portrait_id": 1,
      "state": "GREETING",
      "clip_id": 5,
      "started_at": "2025-01-01 12:00:00",
      "ended_at": "2025-01-01 12:00:05",
      "trigger_type": "MOTION_DETECTED",
      "metadata": {}
    }
  ]
}
```

---

## Video Serving

### Serve Video File

Serve the video file for an animation clip.

**Endpoint**: `GET /video/<clip_id>`

**Parameters**:
- `clip_id` (integer, path): ID of the animation clip

**Response**: Video file (MP4) with `video/mp4` MIME type

---

## Health Check

### Check API Health

Check if the API is running and get status information.

**Endpoint**: `GET /health`

**Response**:
```json
{
  "success": true,
  "status": "running",
  "active_portraits": 2
}
```

---

## Error Responses

All endpoints return consistent error responses:

```json
{
  "success": false,
  "error": "Error message describing what went wrong"
}
```

Common HTTP status codes:
- `200 OK`: Request successful
- `400 Bad Request`: Invalid request parameters
- `404 Not Found`: Resource not found
- `500 Internal Server Error`: Server error occurred

---

## Complete Workflow Example

Here's an example of creating a portrait with a generated scene:

### 1. Create Portrait with Scene Generation

```bash
curl -X POST http://localhost:5000/api/portraits \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Medieval Knight",
    "source_image_path": "/data/portraits/knight.jpg",
    "description": "Portrait of a brave knight",
    "personality": "Noble and courageous",
    "mood": "determined",
    "scene_description": "medieval castle interior with stone walls, torches, and dramatic lighting",
    "scene_style": "photorealistic",
    "scene_lighting": "dramatic",
    "scene_time_of_day": "evening",
    "remove_background": true
  }'
```

**Response**:
```json
{
  "success": true,
  "portrait_id": 1,
  "scene_id": 1,
  "scene_path": "/data/scenes/scene_1_Medieval Knight.png",
  "nobg_path": "/data/portraits_nobg/knight_nobg.png"
}
```

### 2. Generate Animations

```bash
curl -X POST http://localhost:5000/api/portraits/1/generate \
  -H "Content-Type: application/json" \
  -d '{
    "states": ["IDLE", "GREETING", "NOTICING", "RETURNING"]
  }'
```

### 3. Get Current Animation

```bash
curl http://localhost:5000/api/portraits/1/current-clip
```

### 4. Report Motion Detection

```bash
curl -X POST http://localhost:5000/api/detection/motion \
  -H "Content-Type: application/json" \
  -d '{
    "portrait_id": 1,
    "confidence": 0.9,
    "person_count": 1
  }'
```

---

## Notes

- **Scene Generation**: Scene generation using Stable Diffusion can take 30-60 seconds depending on your hardware and the number of inference steps.
- **GPU Acceleration**: For best performance with scene generation, use a CUDA-compatible GPU.
- **Background Removal**: Background removal provides clean alpha channel extraction suitable for compositing.
- **State Machine**: The state machine automatically manages transitions based on detection events and timers.
- **File Paths**: All file paths should be absolute or relative to the backend directory.

---

## Support

For issues or questions, please refer to the project repository or documentation.
