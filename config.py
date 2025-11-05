"""
EmotiGesture - Clash Royale Edition
Configuration file for gesture mappings and settings
"""

import os

# Project paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
EMOTE_DIR = os.path.join(BASE_DIR, "EmoteSet")
AUDIO_DIR = os.path.join(BASE_DIR, "Audio")

# Emoji file paths
EMOJIS = {
    'crying_goblin': os.path.join(EMOTE_DIR, 'crying_goblin.gif'),
    'shrug_wizard': os.path.join(EMOTE_DIR, 'shrug_wizard.gif'),
    'cool_barbarian': os.path.join(EMOTE_DIR, 'cool_barbarian.gif'),
    'cute_princess': os.path.join(EMOTE_DIR, 'cute_princess.gif'),
    'strong_goblin': os.path.join(EMOTE_DIR, 'strong_goblin.gif'),
    'laughing_king': os.path.join(EMOTE_DIR, 'laughing_king.gif'),
}

# Audio file paths
SOUNDS = {
    'laughing_king': os.path.join(AUDIO_DIR, 'he-he-he-haw.mp3'),
}

# Gesture to Emoji mapping
GESTURE_EMOJI_MAP = {
    'face_rub': 'crying_goblin',          # Hands on face rubbing
    'shrug': 'shrug_wizard',               # Both hands open and moving
    'pointing': 'cool_barbarian',          # Index finger pointing
    'chin_rest': 'cute_princess',          # Both hands under chin
    'thumbs_down': 'strong_goblin',        # Two thumbs down
    'peace': 'laughing_king',              # Peace/Victory sign
}

# Emoji animation settings
EMOJI_SETTINGS = {
    'size': (300, 300),                    # Emoji display size
    'duration': 3.0,                       # How long emoji stays on screen (seconds)
    'bounce_speed': 5,                     # Bounce animation speed
    'fade_speed': 10,                      # Fade out speed
}

# Gesture detection settings
DETECTION_SETTINGS = {
    'min_detection_confidence': 0.7,
    'min_tracking_confidence': 0.7,
    'cooldown': 2.0,                       # Seconds between same gesture triggers
}

# Camera settings
CAMERA_SETTINGS = {
    'width': 1280,
    'height': 720,
    'fps': 30,
}

# Display settings
DISPLAY_SETTINGS = {
    'show_landmarks': False,               # Show hand landmarks on screen
    'show_fps': True,                      # Show FPS counter
    'show_gesture_name': True,             # Show detected gesture name
    'mirror_camera': True,                 # Mirror the camera feed
}