"""
EmotiGesture - Clash Royale Edition
Emoji animation player module
"""

import cv2
import numpy as np
from PIL import Image
import time
import math
from config import EMOJI_SETTINGS, EMOJIS


class EmojiPlayer:
    def __init__(self):
        self.active_emojis = []  # List of currently playing emojis
        self.emoji_cache = {}    # Cache for loaded GIF frames
        
        # Load all emojis into cache
        self.load_emojis()
    
    def load_emojis(self):
        """Load all emoji GIFs into memory"""
        for emoji_name, emoji_path in EMOJIS.items():
            try:
                self.emoji_cache[emoji_name] = self.load_gif_frames(emoji_path)
                print(f"✅ Loaded: {emoji_name}")
            except Exception as e:
                print(f"❌ Failed to load {emoji_name}: {e}")
    
    def load_gif_frames(self, gif_path):
        """Load all frames from a GIF file"""
        gif = Image.open(gif_path)
        frames = []
        
        try:
            while True:
                # Convert frame to RGBA
                frame = gif.convert('RGBA')
                # Convert PIL image to numpy array
                frame_np = np.array(frame)
                # Convert RGBA to BGRA for OpenCV
                frame_bgra = cv2.cvtColor(frame_np, cv2.COLOR_RGBA2BGRA)
                frames.append(frame_bgra)
                
                # Move to next frame
                gif.seek(gif.tell() + 1)
        except EOFError:
            pass  # End of GIF
        
        return frames
    
    def trigger_emoji(self, emoji_name, frame_shape):
        """Trigger an emoji animation"""
        if emoji_name not in self.emoji_cache:
            print(f"⚠️ Emoji not found: {emoji_name}")
            return
        
        h, w, _ = frame_shape
        
        # Create new emoji instance
        emoji_instance = {
            'name': emoji_name,
            'frames': self.emoji_cache[emoji_name],
            'current_frame': 0,
            'start_time': time.time(),
            'duration': EMOJI_SETTINGS['duration'],
            'position': [w // 2, h // 2],  # Center of screen
            'velocity': [0, -EMOJI_SETTINGS['bounce_speed']],  # Initial upward velocity
            'alpha': 255,  # Full opacity
            'scale': 1.0,  # Normal size
            'bounce_phase': 0,  # For bounce animation
        }
        
        self.active_emojis.append(emoji_instance)
    
    def update_emojis(self, current_time):
        """Update all active emoji animations"""
        emojis_to_remove = []
        
        for i, emoji in enumerate(self.active_emojis):
            elapsed_time = current_time - emoji['start_time']
            
            # Check if emoji should be removed
            if elapsed_time >= emoji['duration']:
                emojis_to_remove.append(i)
                continue
            
            # Update frame animation
            frame_count = len(emoji['frames'])
            emoji['current_frame'] = int((elapsed_time * 15) % frame_count)  # 15 fps for GIF
            
            # Update bounce animation
            emoji['bounce_phase'] += 0.15
            bounce_offset = math.sin(emoji['bounce_phase']) * 20
            emoji['position'][1] += bounce_offset * 0.1
            
            # Update scale (slight pulsing effect)
            emoji['scale'] = 1.0 + math.sin(elapsed_time * 3) * 0.1
            
            # Fade out effect in last 0.5 seconds
            if elapsed_time > emoji['duration'] - 0.5:
                fade_progress = (emoji['duration'] - elapsed_time) / 0.5
                emoji['alpha'] = int(255 * fade_progress)
        
        # Remove expired emojis
        for i in reversed(emojis_to_remove):
            self.active_emojis.pop(i)
    
    def draw_emojis(self, frame):
        """Draw all active emojis on the frame"""
        current_time = time.time()
        self.update_emojis(current_time)
        
        for emoji in self.active_emojis:
            try:
                # Get current frame
                current_frame = emoji['frames'][emoji['current_frame']]
                
                # Resize emoji
                size = EMOJI_SETTINGS['size']
                scaled_size = (
                    int(size[0] * emoji['scale']),
                    int(size[1] * emoji['scale'])
                )
                resized_emoji = cv2.resize(current_frame, scaled_size)
                
                # Get position
                x = int(emoji['position'][0] - scaled_size[0] // 2)
                y = int(emoji['position'][1] - scaled_size[1] // 2)
                
                # Ensure emoji stays within frame bounds
                h, w, _ = frame.shape
                x = max(0, min(x, w - scaled_size[0]))
                y = max(0, min(y, h - scaled_size[1]))
                
                # Apply alpha blending
                self.overlay_image_alpha(
                    frame,
                    resized_emoji,
                    (x, y),
                    emoji['alpha']
                )
                
            except Exception as e:
                print(f"⚠️ Error drawing emoji: {e}")
    
    def overlay_image_alpha(self, background, overlay, position, alpha=255):
        """Overlay an image with alpha channel onto background"""
        x, y = position
        h, w = overlay.shape[:2]
        bg_h, bg_w = background.shape[:2]
        
        # Ensure overlay fits within background
        if x + w > bg_w:
            w = bg_w - x
            overlay = overlay[:, :w]
        if y + h > bg_h:
            h = bg_h - y
            overlay = overlay[:h, :]
        
        if w <= 0 or h <= 0:
            return
        
        # Extract alpha channel
        if overlay.shape[2] == 4:
            overlay_alpha = overlay[:, :, 3] / 255.0
            overlay_alpha = overlay_alpha * (alpha / 255.0)  # Apply additional alpha
            overlay_colors = overlay[:, :, :3]
        else:
            overlay_alpha = np.ones((h, w)) * (alpha / 255.0)
            overlay_colors = overlay[:, :, :3]
        
        # Get the region of interest from background
        roi = background[y:y+h, x:x+w]
        
        # Blend the overlay with the background
        for c in range(3):
            roi[:, :, c] = (
                overlay_alpha * overlay_colors[:, :, c] +
                (1 - overlay_alpha) * roi[:, :, c]
            )
        
        background[y:y+h, x:x+w] = roi
    
    def get_active_emoji_count(self):
        """Get number of currently active emojis"""
        return len(self.active_emojis)
    
    def clear_all_emojis(self):
        """Remove all active emojis"""
        self.active_emojis.clear()