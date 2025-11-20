"""
State Machine Configuration for Living Portraits
Defines states, transitions, and behavior rules
"""

from enum import Enum
from typing import Dict, List, Optional
from dataclasses import dataclass

class PortraitState(Enum):
    """Portrait animation states"""
    IDLE = "IDLE"                   # Looping through idle activities
    NOTICING = "NOTICING"           # Just detected a person
    GREETING = "GREETING"           # Actively greeting the person
    RETURNING = "RETURNING"         # Transitioning back to idle
    SLEEPING = "SLEEPING"           # Low-activity state (optional)

class TriggerType(Enum):
    """Event triggers for state transitions"""
    TIMER = "TIMER"                 # Time-based trigger
    MOTION_DETECTED = "MOTION_DETECTED"  # Person detected via webcam
    COMPLETED = "COMPLETED"         # Animation/state completed
    RANDOM = "RANDOM"               # Random probability-based
    MANUAL = "MANUAL"               # Manual override

@dataclass
class StateConfig:
    """Configuration for each state"""
    name: PortraitState
    min_duration: float             # Minimum time in state (seconds)
    max_duration: float             # Maximum time in state (seconds)
    allowed_transitions: List[PortraitState]
    animation_types: List[str]      # Types of animations for this state
    loop_animations: bool           # Whether to loop animations
    description: str

@dataclass
class TransitionRule:
    """Rules for transitioning between states"""
    from_state: PortraitState
    to_state: PortraitState
    trigger: TriggerType
    priority: int                   # Higher priority = evaluated first
    conditions: Dict                # Additional conditions (confidence, time, etc.)

# State configurations
STATE_CONFIGS = {
    PortraitState.IDLE: StateConfig(
        name=PortraitState.IDLE,
        min_duration=10.0,
        max_duration=60.0,
        allowed_transitions=[PortraitState.NOTICING, PortraitState.SLEEPING],
        animation_types=["reading", "writing", "thinking", "looking_around", "adjusting_glasses"],
        loop_animations=True,
        description="Natural idle activities, looping continuously"
    ),

    PortraitState.NOTICING: StateConfig(
        name=PortraitState.NOTICING,
        min_duration=1.0,
        max_duration=3.0,
        allowed_transitions=[PortraitState.GREETING],
        animation_types=["looking_up", "turning_head", "eye_contact", "slight_smile"],
        loop_animations=False,
        description="Initial acknowledgment of person's presence"
    ),

    PortraitState.GREETING: StateConfig(
        name=PortraitState.GREETING,
        min_duration=3.0,
        max_duration=10.0,
        allowed_transitions=[PortraitState.RETURNING],
        animation_types=["greeting", "welcome", "hello", "nice_to_see_you"],
        loop_animations=False,
        description="Active greeting with brief comment"
    ),

    PortraitState.RETURNING: StateConfig(
        name=PortraitState.RETURNING,
        min_duration=2.0,
        max_duration=5.0,
        allowed_transitions=[PortraitState.IDLE],
        animation_types=["returning_to_activity", "settling_back", "looking_down"],
        loop_animations=False,
        description="Smooth transition back to idle activity"
    ),

    PortraitState.SLEEPING: StateConfig(
        name=PortraitState.SLEEPING,
        min_duration=30.0,
        max_duration=300.0,
        allowed_transitions=[PortraitState.IDLE, PortraitState.NOTICING],
        animation_types=["eyes_closed", "minimal_movement", "breathing"],
        loop_animations=True,
        description="Low-activity state during long periods of no detection"
    ),
}

# Transition rules (evaluated in priority order)
TRANSITION_RULES = [
    TransitionRule(
        from_state=PortraitState.IDLE,
        to_state=PortraitState.NOTICING,
        trigger=TriggerType.MOTION_DETECTED,
        priority=100,
        conditions={"min_confidence": 0.7, "cooldown_seconds": 30}
    ),

    TransitionRule(
        from_state=PortraitState.NOTICING,
        to_state=PortraitState.GREETING,
        trigger=TriggerType.COMPLETED,
        priority=90,
        conditions={"delay_seconds": 0.5}
    ),

    TransitionRule(
        from_state=PortraitState.GREETING,
        to_state=PortraitState.RETURNING,
        trigger=TriggerType.COMPLETED,
        priority=80,
        conditions={}
    ),

    TransitionRule(
        from_state=PortraitState.RETURNING,
        to_state=PortraitState.IDLE,
        trigger=TriggerType.COMPLETED,
        priority=70,
        conditions={}
    ),

    TransitionRule(
        from_state=PortraitState.IDLE,
        to_state=PortraitState.SLEEPING,
        trigger=TriggerType.TIMER,
        priority=20,
        conditions={"no_detection_minutes": 10, "probability": 0.3}
    ),

    TransitionRule(
        from_state=PortraitState.SLEEPING,
        to_state=PortraitState.NOTICING,
        trigger=TriggerType.MOTION_DETECTED,
        priority=95,
        conditions={"min_confidence": 0.6}
    ),
]

# Animation library: predefined animations for each state/activity
IDLE_ANIMATIONS = [
    {"name": "reading_book", "text": "Hmm, interesting...", "duration": 8.0},
    {"name": "writing_notes", "text": "Let me write this down.", "duration": 10.0},
    {"name": "thinking", "text": "", "duration": 6.0},  # Silent thinking
    {"name": "looking_around", "text": "Where did I put that?", "duration": 7.0},
    {"name": "adjusting_glasses", "text": "", "duration": 4.0},
    {"name": "sipping_tea", "text": "", "duration": 5.0},
]

NOTICING_ANIMATIONS = [
    {"name": "look_up_1", "text": "Oh?", "duration": 1.5},
    {"name": "look_up_2", "text": "Ah!", "duration": 1.2},
    {"name": "turn_head", "text": "", "duration": 1.0},
    {"name": "slight_smile", "text": "", "duration": 1.5},
]

GREETING_ANIMATIONS = [
    {"name": "hello_1", "text": "Hello there! How are you today?", "duration": 4.0},
    {"name": "hello_2", "text": "Oh, hello! Nice to see you!", "duration": 3.5},
    {"name": "welcome", "text": "Welcome! What can I help you with?", "duration": 4.5},
    {"name": "good_day", "text": "Good day to you! Lovely weather, isn't it?", "duration": 5.0},
    {"name": "greetings", "text": "Greetings! I hope you're doing well.", "duration": 4.0},
]

RETURNING_ANIMATIONS = [
    {"name": "return_1", "text": "Well, back to work.", "duration": 3.0},
    {"name": "return_2", "text": "Now, where was I?", "duration": 2.5},
    {"name": "settle_back", "text": "", "duration": 2.0},
]

# Map states to animation libraries
STATE_ANIMATION_LIBRARY = {
    PortraitState.IDLE: IDLE_ANIMATIONS,
    PortraitState.NOTICING: NOTICING_ANIMATIONS,
    PortraitState.GREETING: GREETING_ANIMATIONS,
    PortraitState.RETURNING: RETURNING_ANIMATIONS,
}

# General settings
SETTINGS = {
    "default_state": PortraitState.IDLE,
    "detection_cooldown_seconds": 30,  # Min time between detections
    "max_greeting_per_hour": 5,        # Limit greetings to avoid spam
    "animation_transition_blend_ms": 500,  # Smooth transition time
    "enable_sleeping_state": True,
    "sleeping_trigger_minutes": 10,
}
