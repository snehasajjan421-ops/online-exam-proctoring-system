import cv2
import mediapipe as mp
import numpy as np
import time
import json
import websocket
import threading
from datetime import datetime

class AIProctoring:
    def __init__(self, session_id, ws_url='ws://localhost:8000/ws/proctoring/'):
        self.session_id = session_id
        self.ws_url = f"{ws_url}{session_id}/"
        self.ws = None
        self.connect_ws()

        self.mp_face_detection = mp.solutions.face_detection
        self.face_detection = self.mp_face_detection.FaceDetection(min_detection_confidence=0.5)
        self.mp_pose = mp.solutions.pose
        self.pose = self.mp_pose.Pose(min_detection_confidence=0.5, min_tracking_confidence=0.5)

        self.cap = cv2.VideoCapture(0)
        self.last_face_time = time.time()
        self.eye_closed_time = 0
        self.head_pose_warnings = 0

    def connect_ws(self):
        try:
            self.ws = websocket.create_connection(self.ws_url)
        except Exception as e:
            print(f"WebSocket connection failed: {e}")

    def send_violation(self, violation_type, description):
        if self.ws:
            data = {
                'violation_type': violation_type,
                'description': description,
                'timestamp': str(datetime.now())
            }
            self.ws.send(json.dumps(data))

    def detect_faces(self, frame):
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.face_detection.process(rgb_frame)
        faces = []
        if results.detections:
            for detection in results.detections:
                bboxC = detection.location_data.relative_bounding_box
                ih, iw, _ = frame.shape
                x, y, w, h = int(bboxC.xmin * iw), int(bboxC.ymin * ih), int(bboxC.width * iw), int(bboxC.height * ih)
                faces.append((x, y, w, h))
        return faces

    def detect_pose(self, frame):
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.pose.process(rgb_frame)
        if results.pose_landmarks:
            landmarks = results.pose_landmarks.landmark
            # Simple head pose estimation
            nose = landmarks[self.mp_pose.PoseLandmark.NOSE]
            left_eye = landmarks[self.mp_pose.PoseLandmark.LEFT_EYE]
            right_eye = landmarks[self.mp_pose.PoseLandmark.RIGHT_EYE]
            # Calculate if looking away (simple check)
            if nose.x < 0.3 or nose.x > 0.7:
                return 'looking_away'
        return 'normal'

    def run(self):
        while True:
            ret, frame = self.cap.read()
            if not ret:
                break

            faces = self.detect_faces(frame)
            pose_status = self.detect_pose(frame)

            if len(faces) == 0:
                if time.time() - self.last_face_time > 5:
                    self.send_violation('no_face', 'No face detected for 5 seconds')
            else:
                self.last_face_time = time.time()

            if len(faces) > 1:
                self.send_violation('multiple_faces', 'Multiple faces detected')

            if pose_status == 'looking_away':
                self.head_pose_warnings += 1
                if self.head_pose_warnings > 10:
                    self.send_violation('head_pose', 'Head turned away for extended period')

            # Display
            for (x, y, w, h) in faces:
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)

            cv2.imshow('Proctoring', frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

        self.cap.release()
        cv2.destroyAllWindows()
        if self.ws:
            self.ws.close()

if __name__ == '__main__':
    import sys
    session_id = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    proctor = AIProctoring(session_id)
    proctor.run()