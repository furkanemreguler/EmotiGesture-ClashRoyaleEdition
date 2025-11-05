"""
EmotiGesture - Clash Royale Edition
Main application file
"""

import cv2
import time
import pygame
from gesture_detector import GestureDetector
from emoji_player import EmojiPlayer
from config import (
    GESTURE_EMOJI_MAP,
    CAMERA_SETTINGS,
    DISPLAY_SETTINGS,
    SOUNDS
)


class EmotiGesture:
    def __init__(self):
        print("=" * 60)
        print("🎮 EmotiGesture - Clash Royale Edition")
        print("=" * 60)
        
        # Initialize components
        self.gesture_detector = GestureDetector()
        self.emoji_player = EmojiPlayer()
        
        # Initialize pygame for audio
        pygame.mixer.init()
        self.load_sounds()
        
        # Initialize camera
        self.cap = cv2.VideoCapture(0)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, CAMERA_SETTINGS['width'])
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CAMERA_SETTINGS['height'])
        self.cap.set(cv2.CAP_PROP_FPS, CAMERA_SETTINGS['fps'])
        
        # FPS calculation
        self.fps_counter = 0
        self.fps_start_time = time.time()
        self.current_fps = 0
        
        # Track which sounds have been played
        self.sound_played = {}
        
        print("\n✅ Initialization complete!")
        print("\n📋 Gesture Mappings:")
        print("   👋 Face Rub (hands on eyes) → Crying Goblin")
        print("   🤷 Shrug (both hands up) → Shrug Wizard")
        print("   ☝️  Pointing (index finger) → Cool Barbarian")
        print("   🙏 Chin Rest (hands under chin) → Cute Princess")
        print("   👎 Two Thumbs Down → Strong Goblin")
        print("   ✌️  Peace Sign → Laughing King (HE HE HE HAW!)")
        print("\n⌨️  Controls:")
        print("   Q - Quit")
        print("   L - Toggle landmarks")
        print("   C - Clear all emojis")
        print("=" * 60)
    
    def load_sounds(self):
        """Load sound effects"""
        self.sounds = {}
        for sound_name, sound_path in SOUNDS.items():
            try:
                self.sounds[sound_name] = pygame.mixer.Sound(sound_path)
                print(f"🔊 Loaded sound: {sound_name}")
            except Exception as e:
                print(f"⚠️ Failed to load sound {sound_name}: {e}")
    
    def play_sound(self, emoji_name):
        """Play sound effect for emoji (only once per trigger)"""
        if emoji_name in self.sounds:
            # Create unique key for this emoji instance
            current_time = time.time()
            sound_key = f"{emoji_name}_{int(current_time * 10)}"
            
            # Check if this sound was recently played
            if sound_key not in self.sound_played:
                self.sounds[emoji_name].play()
                self.sound_played[sound_key] = current_time
                
                # Clean up old entries (older than 5 seconds)
                keys_to_remove = [
                    key for key, t in self.sound_played.items()
                    if current_time - t > 5
                ]
                for key in keys_to_remove:
                    del self.sound_played[key]
    
    def calculate_fps(self):
        """Calculate and update FPS"""
        self.fps_counter += 1
        if self.fps_counter >= 10:
            current_time = time.time()
            time_diff = current_time - self.fps_start_time
            self.current_fps = self.fps_counter / time_diff
            self.fps_counter = 0
            self.fps_start_time = current_time
    
    def draw_ui(self, frame, detected_gesture=None):
        """Draw UI elements on frame"""
        h, w, _ = frame.shape
        
        # Semi-transparent overlay for top bar
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (w, 80), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.3, frame, 0.7, 0, frame)
        
        # FPS counter
        if DISPLAY_SETTINGS['show_fps']:
            cv2.putText(
                frame,
                f"FPS: {int(self.current_fps)}",
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 0),
                2
            )
        
        # Active emojis count
        emoji_count = self.emoji_player.get_active_emoji_count()
        cv2.putText(
            frame,
            f"Active Emojis: {emoji_count}",
            (10, 60),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (255, 255, 255),
            2
        )
        
        # Detected gesture
        if DISPLAY_SETTINGS['show_gesture_name'] and detected_gesture:
            gesture_text = detected_gesture.replace('_', ' ').title()
            emoji_name = GESTURE_EMOJI_MAP.get(detected_gesture, 'Unknown')
            
            # Draw gesture detection box
            text = f"🎯 {gesture_text} → {emoji_name.replace('_', ' ').title()}"
            text_size = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.8, 2)[0]
            
            # Background box
            box_x = w - text_size[0] - 20
            box_y = 10
            cv2.rectangle(
                frame,
                (box_x - 10, box_y),
                (w - 10, box_y + 50),
                (0, 255, 0),
                -1
            )
            
            # Text
            cv2.putText(
                frame,
                text,
                (box_x, box_y + 35),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 0, 0),
                2
            )
        
        # Controls hint at bottom
        controls_text = "Q: Quit | L: Landmarks | C: Clear"
        cv2.putText(
            frame,
            controls_text,
            (10, h - 20),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            (200, 200, 200),
            1
        )
    
    def run(self):
        """Main application loop"""
        while True:
            ret, frame = self.cap.read()
            if not ret:
                print("❌ Failed to read from camera!")
                break
            
            # Mirror camera feed if enabled
            if DISPLAY_SETTINGS['mirror_camera']:
                frame = cv2.flip(frame, 1)
            
            # Calculate FPS
            self.calculate_fps()
            
            # Detect hands
            results = self.gesture_detector.detect_hands(frame)
            
            # Recognize gesture
            detected_gesture = None
            if results.multi_hand_landmarks:
                detected_gesture = self.gesture_detector.recognize_gesture(
                    results,
                    frame.shape
                )
                
                # Trigger emoji if gesture detected and cooldown passed
                if detected_gesture and self.gesture_detector.can_trigger_gesture(detected_gesture):
                    emoji_name = GESTURE_EMOJI_MAP.get(detected_gesture)
                    if emoji_name:
                        print(f"✨ Triggered: {emoji_name}")
                        self.emoji_player.trigger_emoji(emoji_name, frame.shape)
                        
                        # Play sound for laughing king
                        if emoji_name == 'laughing_king':
                            self.play_sound(emoji_name)
                
                # Draw hand landmarks if enabled
                if DISPLAY_SETTINGS['show_landmarks']:
                    self.gesture_detector.draw_landmarks(frame, results)
            
            # Draw active emojis
            self.emoji_player.draw_emojis(frame)
            
            # Draw UI
            self.draw_ui(frame, detected_gesture)
            
            # Display frame
            cv2.imshow('EmotiGesture - Clash Royale Edition', frame)
            
            # Handle keyboard input
            key = cv2.waitKey(1) & 0xFF
            
            if key == ord('q'):
                print("\n👋 Quitting...")
                break
            elif key == ord('l'):
                DISPLAY_SETTINGS['show_landmarks'] = not DISPLAY_SETTINGS['show_landmarks']
                status = "ON" if DISPLAY_SETTINGS['show_landmarks'] else "OFF"
                print(f"🖐️ Landmarks: {status}")
            elif key == ord('c'):
                self.emoji_player.clear_all_emojis()
                print("🧹 Cleared all emojis")
        
        # Cleanup
        self.cleanup()
    
    def cleanup(self):
        """Release resources"""
        print("\n🧹 Cleaning up...")
        self.cap.release()
        cv2.destroyAllWindows()
        self.gesture_detector.close()
        pygame.mixer.quit()
        print("✅ Cleanup complete!")


def main():
    try:
        app = EmotiGesture()
        app.run()
    except KeyboardInterrupt:
        print("\n⚠️ Interrupted by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()