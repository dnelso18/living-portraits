"""
Flask API for Living Portraits System
Provides endpoints for state management, animation serving, and webcam detection
"""

from flask import Flask, jsonify, request, send_file, send_from_directory
from flask_cors import CORS
import os
import sys
from pathlib import Path

# Add backend to path
sys.path.append(os.path.dirname(__file__))

from models.database import Database
from controllers.state_machine import PortraitStateMachine
from services.animation_generator import AnimationGenerator
from services.scene_generator import SceneGenerator
from services.background_remover import BackgroundRemover
from services.compositor import Compositor
from config.state_config import PortraitState, TriggerType

app = Flask(__name__)
CORS(app)  # Enable CORS for frontend

# Initialize services
db = Database()
generator = AnimationGenerator(db)
scene_generator = SceneGenerator()
background_remover = BackgroundRemover()
compositor = Compositor()

# Store active state machines (portrait_id -> state_machine)
active_state_machines = {}

def get_state_machine(portrait_id: int) -> PortraitStateMachine:
    """Get or create state machine for portrait"""
    if portrait_id not in active_state_machines:
        active_state_machines[portrait_id] = PortraitStateMachine(portrait_id, db)
    return active_state_machines[portrait_id]

# ===== Portrait Management Endpoints =====

@app.route('/api/portraits', methods=['GET'])
def list_portraits():
    """List all active portraits"""
    try:
        portraits = db.list_portraits(active_only=True)
        return jsonify({
            'success': True,
            'portraits': portraits
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/portraits', methods=['POST'])
def create_portrait():
    """Create a new portrait with optional scene generation"""
    try:
        data = request.json

        # Create basic portrait
        portrait_id = db.create_portrait(
            name=data['name'],
            source_image_path=data['source_image_path'],
            description=data.get('description')
        )

        # Update personality and mood if provided
        personality = data.get('personality')
        mood = data.get('mood')
        if personality or mood:
            db.update_portrait_attributes(portrait_id, personality=personality, mood=mood)

        # Associate with existing scene if scene_id provided
        scene_id = data.get('scene_id')
        if scene_id:
            db.update_portrait_scene(portrait_id, scene_id)

        response = {
            'success': True,
            'portrait_id': portrait_id
        }

        # Optional: Generate scene if scene description provided
        scene_description = data.get('scene_description')
        if scene_description:
            print(f"[API] Generating scene for portrait {portrait_id}")

            # Generate scene with optional parameters
            scene_name = f"scene_{portrait_id}_{data['name']}"
            scene_style = data.get('scene_style', 'photorealistic')
            scene_lighting = data.get('scene_lighting', 'natural')
            scene_time = data.get('scene_time_of_day', 'afternoon')

            scene_image = scene_generator.generate_scene(
                description=scene_description,
                style=scene_style,
                lighting=scene_lighting,
                time_of_day=scene_time
            )

            # Save scene
            paths = scene_generator.save_scene(scene_image, scene_name, create_thumbnail=True)

            # Store in database
            generated_scene_id = db.create_scene(
                name=scene_name,
                description=scene_description,
                image_path=paths['image_path'],
                thumbnail_path=paths.get('thumbnail_path'),
                style=scene_style,
                lighting=scene_lighting,
                time_of_day=scene_time
            )

            # Link scene to portrait
            db.update_portrait_scene(portrait_id, generated_scene_id)

            response['scene_id'] = generated_scene_id
            response['scene_path'] = paths['image_path']

        # Optional: Remove background if requested
        if data.get('remove_background', False):
            print(f"[API] Removing background from portrait {portrait_id}")

            nobg_path = background_remover.process_and_save(data['source_image_path'])
            db.update_portrait_nobg(portrait_id, nobg_path)

            response['nobg_path'] = nobg_path

        return jsonify(response)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/portraits/<int:portrait_id>', methods=['GET'])
def get_portrait(portrait_id):
    """Get portrait details"""
    try:
        portrait = db.get_portrait(portrait_id)
        if not portrait:
            return jsonify({'success': False, 'error': 'Portrait not found'}), 404

        return jsonify({
            'success': True,
            'portrait': portrait
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ===== Scene Management Endpoints =====

@app.route('/api/scenes', methods=['GET'])
def list_scenes():
    """List all scenes"""
    try:
        style = request.args.get('style')
        scenes = db.list_scenes(style=style)
        return jsonify({
            'success': True,
            'scenes': scenes
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/scenes/<int:scene_id>', methods=['GET'])
def get_scene(scene_id):
    """Get scene details"""
    try:
        scene = db.get_scene(scene_id)
        if not scene:
            return jsonify({'success': False, 'error': 'Scene not found'}), 404

        return jsonify({
            'success': True,
            'scene': scene
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/scenes/generate', methods=['POST'])
def generate_scene():
    """Generate a new scene from text description"""
    try:
        data = request.json

        # Required fields
        name = data['name']
        description = data['description']

        # Optional fields
        style = data.get('style', 'photorealistic')
        lighting = data.get('lighting', 'natural')
        time_of_day = data.get('time_of_day', 'afternoon')
        width = data.get('width', 1024)
        height = data.get('height', 768)
        num_inference_steps = data.get('num_inference_steps', 30)
        guidance_scale = data.get('guidance_scale', 7.5)
        seed = data.get('seed')

        # Generate scene
        print(f"[API] Generating scene: {name}")
        scene_image = scene_generator.generate_scene(
            description=description,
            style=style,
            lighting=lighting,
            time_of_day=time_of_day,
            width=width,
            height=height,
            num_inference_steps=num_inference_steps,
            guidance_scale=guidance_scale,
            seed=seed
        )

        # Save scene
        paths = scene_generator.save_scene(scene_image, name, create_thumbnail=True)

        # Store in database
        scene_id = db.create_scene(
            name=name,
            description=description,
            image_path=paths['image_path'],
            thumbnail_path=paths.get('thumbnail_path'),
            style=style,
            lighting=lighting,
            time_of_day=time_of_day,
            metadata=data.get('metadata')
        )

        print(f"[API] Scene generated with ID: {scene_id}")

        return jsonify({
            'success': True,
            'scene_id': scene_id,
            'image_path': paths['image_path'],
            'thumbnail_path': paths.get('thumbnail_path')
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/scenes/<int:scene_id>', methods=['DELETE'])
def delete_scene(scene_id):
    """Delete a scene"""
    try:
        db.delete_scene(scene_id)
        return jsonify({
            'success': True,
            'message': 'Scene deleted successfully'
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ===== Background Removal and Compositing Endpoints =====

@app.route('/api/portraits/remove-background', methods=['POST'])
def remove_background():
    """Remove background from portrait image"""
    try:
        data = request.json
        image_path = data['image_path']

        # Optional parameters
        alpha_matting = data.get('alpha_matting', True)
        alpha_matting_foreground_threshold = data.get('alpha_matting_foreground_threshold', 240)
        alpha_matting_background_threshold = data.get('alpha_matting_background_threshold', 10)

        print(f"[API] Removing background from: {image_path}")

        # Process image
        nobg_path = background_remover.process_and_save(
            image_path,
            alpha_matting=alpha_matting,
            alpha_matting_foreground_threshold=alpha_matting_foreground_threshold,
            alpha_matting_background_threshold=alpha_matting_background_threshold
        )

        print(f"[API] Background removed: {nobg_path}")

        return jsonify({
            'success': True,
            'nobg_path': nobg_path
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/portraits/composite', methods=['POST'])
def composite_portrait():
    """Composite portrait with scene background"""
    try:
        data = request.json

        # Required fields
        portrait_path = data['portrait_path']  # Path to portrait with transparent bg
        scene_path = data['scene_path']  # Path to scene background

        # Optional fields
        portrait_scale = data.get('portrait_scale', 0.8)
        position = tuple(data.get('position', [0.5, 0.5]))  # [x, y] normalized
        match_lighting = data.get('match_lighting', True)
        add_shadow = data.get('add_shadow', True)

        print(f"[API] Compositing portrait with scene")

        # Composite
        composite_image = compositor.composite_portrait_with_scene(
            portrait_path=portrait_path,
            scene_path=scene_path,
            portrait_scale=portrait_scale,
            position=position,
            match_lighting=match_lighting,
            add_shadow=add_shadow
        )

        # Save composite
        output_filename = f"composite_{Path(portrait_path).stem}_{Path(scene_path).stem}.png"
        output_path = compositor.composites_path / output_filename
        composite_image.save(output_path, "PNG", optimize=True)

        print(f"[API] Composite saved: {output_path}")

        return jsonify({
            'success': True,
            'composite_path': str(output_path)
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/portraits/<int:portrait_id>/update-scene', methods=['PUT'])
def update_portrait_scene(portrait_id):
    """Update portrait's associated scene"""
    try:
        data = request.json
        scene_id = data.get('scene_id')  # Can be None to clear scene

        db.update_portrait_scene(portrait_id, scene_id)

        return jsonify({
            'success': True,
            'message': 'Portrait scene updated'
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/portraits/<int:portrait_id>/update-attributes', methods=['PUT'])
def update_portrait_attributes(portrait_id):
    """Update portrait personality and mood"""
    try:
        data = request.json
        personality = data.get('personality')
        mood = data.get('mood')

        db.update_portrait_attributes(portrait_id, personality=personality, mood=mood)

        return jsonify({
            'success': True,
            'message': 'Portrait attributes updated'
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ===== Animation Generation Endpoints =====

@app.route('/api/portraits/<int:portrait_id>/generate', methods=['POST'])
def generate_animations(portrait_id):
    """Pre-generate all animations for a portrait"""
    try:
        # Optional: specify which states to generate
        data = request.json or {}
        states = data.get('states')  # List of state names

        if states:
            state_enums = [PortraitState(s) for s in states]
        else:
            state_enums = None

        # Start generation (this will take a while!)
        summary = generator.pre_generate_portrait_animations(
            portrait_id=portrait_id,
            states_to_generate=state_enums
        )

        return jsonify({
            'success': True,
            'summary': summary
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/portraits/<int:portrait_id>/generation-status', methods=['GET'])
def get_generation_status(portrait_id):
    """Get status of animation generation"""
    try:
        status = generator.get_generation_status(portrait_id)
        return jsonify({
            'success': True,
            'status': status
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ===== State Machine Endpoints =====

@app.route('/api/portraits/<int:portrait_id>/state', methods=['GET'])
def get_current_state(portrait_id):
    """Get current state of portrait"""
    try:
        sm = get_state_machine(portrait_id)
        state_info = sm.get_state_info()

        return jsonify({
            'success': True,
            'state': state_info
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/portraits/<int:portrait_id>/current-clip', methods=['GET'])
def get_current_clip(portrait_id):
    """Get current animation clip to play"""
    try:
        sm = get_state_machine(portrait_id)

        # Check for auto-transitions first
        sm.check_auto_transitions()

        # Select appropriate clip for current state
        clip = sm.select_animation_clip()

        if not clip:
            return jsonify({
                'success': False,
                'error': 'No clips available for current state'
            }), 404

        return jsonify({
            'success': True,
            'clip': clip,
            'state': sm.get_current_state().value
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/portraits/<int:portrait_id>/transition', methods=['POST'])
def trigger_transition(portrait_id):
    """Manually trigger a state transition"""
    try:
        data = request.json
        to_state = PortraitState(data['to_state'])
        trigger = TriggerType(data.get('trigger', 'MANUAL'))

        sm = get_state_machine(portrait_id)
        success = sm.transition_to(to_state, trigger)

        return jsonify({
            'success': success,
            'current_state': sm.get_current_state().value
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ===== Detection Endpoints =====

@app.route('/api/detection/motion', methods=['POST'])
def motion_detected():
    """Handle motion detection event"""
    try:
        data = request.json
        portrait_id = data.get('portrait_id', 1)  # Default to first portrait
        confidence = data.get('confidence', 0.8)
        person_count = data.get('person_count', 1)

        sm = get_state_machine(portrait_id)
        state_changed = sm.handle_motion_detected(confidence, person_count)

        return jsonify({
            'success': True,
            'state_changed': state_changed,
            'current_state': sm.get_current_state().value
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/detection/recent', methods=['GET'])
def get_recent_detections():
    """Get recent detection events"""
    try:
        minutes = int(request.args.get('minutes', 60))
        min_confidence = float(request.args.get('min_confidence', 0.5))

        detections = db.get_recent_detections(minutes, min_confidence)

        return jsonify({
            'success': True,
            'detections': detections
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ===== Video Serving Endpoint =====

@app.route('/api/video/<int:clip_id>', methods=['GET'])
def serve_video(clip_id):
    """Serve video file for a clip"""
    try:
        clip = db.get_clip(clip_id)
        if not clip or not clip['video_path']:
            return jsonify({'success': False, 'error': 'Video not found'}), 404

        if not os.path.exists(clip['video_path']):
            return jsonify({'success': False, 'error': 'Video file not found'}), 404

        return send_file(clip['video_path'], mimetype='video/mp4')
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ===== Activity Log Endpoints =====

@app.route('/api/portraits/<int:portrait_id>/activity', methods=['GET'])
def get_activity_log(portrait_id):
    """Get recent activity log for portrait"""
    try:
        limit = int(request.args.get('limit', 10))
        activities = db.get_recent_activities(portrait_id, limit)

        return jsonify({
            'success': True,
            'activities': activities
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ===== Static File Serving =====

@app.route('/static/scenes/<path:filename>')
def serve_scene(filename):
    """Serve static scene files"""
    try:
        scenes_dir = Path(__file__).parent.parent / 'data' / 'scenes'
        return send_from_directory(scenes_dir, filename)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 404

# ===== Health Check =====

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'success': True,
        'status': 'running',
        'active_portraits': len(active_state_machines)
    })

if __name__ == '__main__':
    print("Starting Living Portraits API...")
    print("API available at: http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)
