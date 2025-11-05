"""
EmotiGesture - Clash Royale Edition
Gesture detection module using MediaPipe
"""

import cv2
import mediapipe as mp
import numpy as np
import time
from config import DETECTION_SETTINGS


class GestureDetector:
    def __init__(self):
        # Initialize MediaPipe Hands
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            max_num_hands=2,
            min_detection_confidence=DETECTION_SETTINGS['min_detection_confidence'],
            min_tracking_confidence=DETECTION_SETTINGS['min_tracking_confidence']
        )
        self.mp_drawing = mp.solutions.drawing_utils
        
        # Gesture cooldown tracking
        self.last_gesture_time = {}
        self.cooldown = DETECTION_SETTINGS['cooldown']
        
    def detect_hands(self, frame):
        """Detect hands in the frame"""
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(rgb_frame)
        return results
    
    def get_landmark_coords(self, landmark, frame_shape):
        """Convert landmark to pixel coordinates"""
        h, w, _ = frame_shape
        return int(landmark.x * w), int(landmark.y * h)
    
    def calculate_distance(self, point1, point2):
        """Calculate Euclidean distance between two points"""
        return np.sqrt((point1[0] - point2[0])**2 + (point1[1] - point2[1])**2)
    
    def is_finger_extended(self, landmarks, finger_tip_id, finger_pip_id):
        """Check if a finger is extended"""
        tip = landmarks[finger_tip_id]
        pip = landmarks[finger_pip_id]
        return tip.y < pip.y
    
    def detect_face_rub(self, hand_landmarks, frame_shape):
        """Detect hands rubbing face (crying gesture)"""
        # Get wrist and middle finger tip positions
        wrist = self.get_landmark_coords(hand_landmarks.landmark[0], frame_shape)
        middle_tip = self.get_landmark_coords(hand_landmarks.landmark[12], frame_shape)
        
        # Check if hand is near face (upper part of frame)
        h, w, _ = frame_shape
        if middle_tip[1] < h * 0.4:  # Upper 40% of frame
            return True
        return False
    
    def detect_shrug(self, hand_landmarks_list, frame_shape):
        """Detect shrug gesture (both hands open and moving)"""
        if len(hand_landmarks_list) < 2:
            return False
        
        # Check if both hands have all fingers extended
        for hand_landmarks in hand_landmarks_list:
            fingers_extended = 0
            # Check thumb (different logic)
            if hand_landmarks.landmark[4].x < hand_landmarks.landmark[3].x:
                fingers_extended += 1
            # Check other fingers
            for tip_id, pip_id in [(8, 6), (12, 10), (16, 14), (20, 18)]:
                if self.is_finger_extended(hand_landmarks.landmark, tip_id, pip_id):
                    fingers_extended += 1
            
            if fingers_extended < 4:  # At least 4 fingers extended
                return False
        
        return True
    
    def detect_pointing(self, hand_landmarks, frame_shape):
        """Detect pointing gesture (index finger extended)"""
        landmarks = hand_landmarks.landmark
        
        # Index finger extended
        index_extended = self.is_finger_extended(landmarks, 8, 6)
        
        # Other fingers closed
        middle_closed = not self.is_finger_extended(landmarks, 12, 10)
        ring_closed = not self.is_finger_extended(landmarks, 16, 14)
        pinky_closed = not self.is_finger_extended(landmarks, 20, 18)
        
        return index_extended and middle_closed and ring_closed and pinky_closed
    
    def detect_chin_rest(self, hand_landmarks_list, frame_shape):
        """Detect chin rest gesture (both hands under chin)"""
        if len(hand_landmarks_list) < 2:
            return False
        
        h, w, _ = frame_shape
        
        # Check if both hands are in the middle-lower part of frame
        for hand_landmarks in hand_landmarks_list:
            wrist = self.get_landmark_coords(hand_landmarks.landmark[0], frame_shape)
            # Should be in middle height (around face level)
            if not (h * 0.3 < wrist[1] < h * 0.6):
                return False
        
        # Check if hands are close to each other (near center)
        hand1_wrist = self.get_landmark_coords(hand_landmarks_list[0].landmark[0], frame_shape)
        hand2_wrist = self.get_landmark_coords(hand_landmarks_list[1].landmark[0], frame_shape)
        
        distance = self.calculate_distance(hand1_wrist, hand2_wrist)
        
        # Hands should be relatively close
        return distance < w * 0.3
    
    def detect_thumbs_down(self, hand_landmarks_list, frame_shape):
        """Detect two thumbs down gesture"""
        if len(hand_landmarks_list) < 2:
            return False
        
        thumbs_down_count = 0
        
        for hand_landmarks in hand_landmarks_list:
            landmarks = hand_landmarks.landmark
            
            # Thumb tip should be below thumb IP joint
            thumb_tip = landmarks[4]
            thumb_ip = landmarks[3]
            
            # Other fingers should be closed
            fingers_closed = 0
            for tip_id, pip_id in [(8, 6), (12, 10), (16, 14), (20, 18)]:
                if not self.is_finger_extended(landmarks, tip_id, pip_id):
                    fingers_closed += 1
            
            # Thumb pointing down and other fingers closed
            if thumb_tip.y > thumb_ip.y and fingers_closed >= 3:
                thumbs_down_count += 1
        
        return thumbs_down_count == 2
    
    def detect_peace(self, hand_landmarks, frame_shape):
        """Detect peace/victory sign (index and middle finger extended)"""
        landmarks = hand_landmarks.landmark
        
        # Index and middle fingers extended
        index_extended = self.is_finger_extended(landmarks, 8, 6)
        middle_extended = self.is_finger_extended(landmarks, 12, 10)
        
        # Ring and pinky closed
        ring_closed = not self.is_finger_extended(landmarks, 16, 14)
        pinky_closed = not self.is_finger_extended(landmarks, 20, 18)
        
        return index_extended and middle_extended and ring_closed and pinky_closed
    
    def recognize_gesture(self, results, frame_shape):
        """Recognize gesture from hand landmarks"""
        if not results.multi_hand_landmarks:
            return None
        
        hand_landmarks_list = results.multi_hand_landmarks
        
        # Check for two-hand gestures first
        if len(hand_landmarks_list) >= 2:
            if self.detect_shrug(hand_landmarks_list, frame_shape):
                return 'shrug'
            if self.detect_chin_rest(hand_landmarks_list, frame_shape):
                return 'chin_rest'
            if self.detect_thumbs_down(hand_landmarks_list, frame_shape):
                return 'thumbs_down'
        
        # Check for single-hand gestures
        for hand_landmarks in hand_landmarks_list:
            if self.detect_face_rub(hand_landmarks, frame_shape):
                return 'face_rub'
            if self.detect_pointing(hand_landmarks, frame_shape):
                return 'pointing'
            if self.detect_peace(hand_landmarks, frame_shape):
                return 'peace'
        
        return None
    
    def can_trigger_gesture(self, gesture_name):
        """Check if gesture can be triggered (cooldown check)"""
        current_time = time.time()
        
        if gesture_name not in self.last_gesture_time:
            self.last_gesture_time[gesture_name] = current_time
            return True
        
        time_since_last = current_time - self.last_gesture_time[gesture_name]
        
        if time_since_last >= self.cooldown:
            self.last_gesture_time[gesture_name] = current_time
            return True
        
        return False
    
    def draw_landmarks(self, frame, results):
        """Draw hand landmarks on frame"""
        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                self.mp_drawing.draw_landmarks(
                    frame,
                    hand_landmarks,
                    self.mp_hands.HAND_CONNECTIONS
                )
    
    def close(self):
        """Release resources"""
        self.hands.close()