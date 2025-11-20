"""
State Machine Controller for Living Portraits
Manages portrait states, transitions, and animation selection
"""

import random
import time
from datetime import datetime, timedelta
from typing import Optional, Dict, List, Tuple
from enum import Enum

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from config.state_config import (
    PortraitState, TriggerType, STATE_CONFIGS, TRANSITION_RULES,
    STATE_ANIMATION_LIBRARY, SETTINGS
)
from models.database import Database

class PortraitStateMachine:
    """Manages state transitions and animation selection for a portrait"""

    def __init__(self, portrait_id: int, db: Database = None):
        self.portrait_id = portrait_id
        self.db = db or Database()

        # Current state tracking
        self.current_state = SETTINGS["default_state"]
        self.state_started_at = datetime.now()
        self.current_clip_id: Optional[int] = None
        self.current_activity_log_id: Optional[int] = None

        # Detection tracking
        self.last_detection_time: Optional[datetime] = None
        self.last_greeting_time: Optional[datetime] = None
        self.greeting_count_last_hour = 0

        # State history
        self.state_history: List[Tuple[PortraitState, datetime]] = []

    def get_current_state(self) -> PortraitState:
        """Get current state"""
        return self.current_state

    def get_state_duration(self) -> float:
        """Get how long in current state (seconds)"""
        return (datetime.now() - self.state_started_at).total_seconds()

    def can_transition(self, to_state: PortraitState, trigger: TriggerType,
                      **trigger_data) -> Tuple[bool, Optional[str]]:
        """
        Check if transition is allowed
        Returns: (can_transition, reason_if_not)
        """
        # Check if transition is allowed from current state
        config = STATE_CONFIGS[self.current_state]
        if to_state not in config.allowed_transitions:
            return False, f"Transition from {self.current_state.value} to {to_state.value} not allowed"

        # Check minimum duration in current state
        if self.get_state_duration() < config.min_duration:
            return False, f"Must stay in {self.current_state.value} for at least {config.min_duration}s"

        # Find matching transition rule
        matching_rule = None
        for rule in TRANSITION_RULES:
            if rule.from_state == self.current_state and rule.to_state == to_state and rule.trigger == trigger:
                matching_rule = rule
                break

        if not matching_rule:
            return False, "No matching transition rule found"

        # Check trigger-specific conditions
        if trigger == TriggerType.MOTION_DETECTED:
            confidence = trigger_data.get('confidence', 0)
            min_confidence = matching_rule.conditions.get('min_confidence', 0.7)

            if confidence < min_confidence:
                return False, f"Confidence {confidence} below threshold {min_confidence}"

            # Check cooldown
            cooldown = matching_rule.conditions.get('cooldown_seconds', 30)
            if self.last_detection_time:
                seconds_since = (datetime.now() - self.last_detection_time).total_seconds()
                if seconds_since < cooldown:
                    return False, f"Detection cooldown: {cooldown - seconds_since:.1f}s remaining"

            # Check greeting rate limit
            if self._check_greeting_rate_limit():
                return False, "Greeting rate limit reached"

        elif trigger == TriggerType.TIMER:
            # Check probability if specified
            probability = matching_rule.conditions.get('probability', 1.0)
            if random.random() > probability:
                return False, f"Random probability check failed ({probability})"

        return True, None

    def transition_to(self, new_state: PortraitState, trigger: TriggerType,
                     **trigger_data) -> bool:
        """
        Attempt to transition to a new state
        Returns: True if transition succeeded
        """
        can_transition, reason = self.can_transition(new_state, trigger, **trigger_data)

        if not can_transition:
            print(f"[StateMachine] Cannot transition: {reason}")
            return False

        # End current activity log
        if self.current_activity_log_id:
            self.db.end_activity(self.current_activity_log_id)

        # Update state
        previous_state = self.current_state
        self.current_state = new_state
        self.state_started_at = datetime.now()
        self.state_history.append((new_state, self.state_started_at))

        # Log the transition
        self.current_activity_log_id = self.db.log_activity(
            portrait_id=self.portrait_id,
            state=new_state.value,
            trigger_type=trigger.value,
            metadata={
                'previous_state': previous_state.value,
                'trigger_data': trigger_data
            }
        )

        # Update detection tracking
        if trigger == TriggerType.MOTION_DETECTED:
            self.last_detection_time = datetime.now()

        if new_state == PortraitState.GREETING:
            self.last_greeting_time = datetime.now()
            self.greeting_count_last_hour += 1

        print(f"[StateMachine] Transitioned: {previous_state.value} -> {new_state.value} ({trigger.value})")
        return True

    def select_animation_clip(self) -> Optional[Dict]:
        """
        Select appropriate animation clip for current state
        Returns clip data or None if no clips available
        """
        # Get clips from database for current state
        clips = self.db.get_clips_by_state(
            portrait_id=self.portrait_id,
            state_type=self.current_state.value,
            generated_only=True
        )

        if not clips:
            print(f"[StateMachine] No generated clips for state {self.current_state.value}")
            return None

        # For now, select randomly
        # TODO: Add more sophisticated selection (history, variety, mood matching)
        selected_clip = random.choice(clips)

        self.current_clip_id = selected_clip['id']

        # Update activity log with clip
        if self.current_activity_log_id:
            with self.db.get_connection() as conn:
                conn.execute(
                    "UPDATE activity_log SET clip_id = ? WHERE id = ?",
                    (selected_clip['id'], self.current_activity_log_id)
                )

        print(f"[StateMachine] Selected clip: {selected_clip['clip_name']}")
        return selected_clip

    def check_auto_transitions(self) -> Optional[PortraitState]:
        """
        Check if any automatic transitions should occur
        Returns new state if transition occurred, None otherwise
        """
        duration = self.get_state_duration()
        config = STATE_CONFIGS[self.current_state]

        # Check if current state exceeded max duration
        if duration >= config.max_duration:
            # Determine next state based on completion
            for rule in TRANSITION_RULES:
                if rule.from_state == self.current_state and rule.trigger == TriggerType.COMPLETED:
                    if self.transition_to(rule.to_state, TriggerType.COMPLETED):
                        return rule.to_state

        # Check timer-based transitions
        for rule in TRANSITION_RULES:
            if rule.from_state == self.current_state and rule.trigger == TriggerType.TIMER:
                min_seconds = rule.conditions.get('min_seconds', 0)
                max_seconds = rule.conditions.get('max_seconds', float('inf'))

                if min_seconds <= duration <= max_seconds:
                    probability = rule.conditions.get('probability', 0.1)

                    if random.random() < probability:
                        if self.transition_to(rule.to_state, TriggerType.TIMER):
                            return rule.to_state

        return None

    def handle_motion_detected(self, confidence: float, person_count: int = 1) -> bool:
        """
        Handle motion detection event
        Returns True if state changed
        """
        # Log detection
        self.db.log_detection(
            confidence=confidence,
            person_count=person_count,
            triggered_state_change=False,
            portrait_id=self.portrait_id
        )

        # Try to transition to NOTICING
        if self.current_state in [PortraitState.IDLE, PortraitState.SLEEPING]:
            if self.transition_to(
                PortraitState.NOTICING,
                TriggerType.MOTION_DETECTED,
                confidence=confidence,
                person_count=person_count
            ):
                # Update detection log
                with self.db.get_connection() as conn:
                    conn.execute(
                        """UPDATE detection_events
                           SET triggered_state_change = 1
                           WHERE id = (SELECT id FROM detection_events ORDER BY detected_at DESC LIMIT 1)"""
                    )
                return True

        return False

    def _check_greeting_rate_limit(self) -> bool:
        """Check if greeting rate limit is exceeded"""
        if not self.last_greeting_time:
            return False

        # Reset counter if more than an hour has passed
        if (datetime.now() - self.last_greeting_time).total_seconds() > 3600:
            self.greeting_count_last_hour = 0
            return False

        max_greetings = SETTINGS.get('max_greeting_per_hour', 5)
        return self.greeting_count_last_hour >= max_greetings

    def get_state_info(self) -> Dict:
        """Get current state information"""
        return {
            'portrait_id': self.portrait_id,
            'current_state': self.current_state.value,
            'state_duration': self.get_state_duration(),
            'current_clip_id': self.current_clip_id,
            'last_detection': self.last_detection_time.isoformat() if self.last_detection_time else None,
            'greeting_count_last_hour': self.greeting_count_last_hour,
            'state_config': {
                'min_duration': STATE_CONFIGS[self.current_state].min_duration,
                'max_duration': STATE_CONFIGS[self.current_state].max_duration,
                'loops': STATE_CONFIGS[self.current_state].loop_animations,
            }
        }
