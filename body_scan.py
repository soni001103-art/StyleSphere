import os
import math

import cv2
import mediapipe as mp


# ============================================================
# MODEL SETUP
# ============================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

MODEL_PATH = os.path.join(
    BASE_DIR,
    "models",
    "pose_landmarker_full.task"
)

BaseOptions = mp.tasks.BaseOptions
RunningMode = mp.tasks.vision.RunningMode
PoseLandmarker = mp.tasks.vision.PoseLandmarker
PoseLandmarkerOptions = mp.tasks.vision.PoseLandmarkerOptions


options = PoseLandmarkerOptions(
    base_options=BaseOptions(
        model_asset_path=MODEL_PATH
    ),
    running_mode=RunningMode.IMAGE,
    num_poses=1
)


# ============================================================
# DISTANCE
# ============================================================

def distance(point1, point2):

    return math.sqrt(
        (point1.x - point2.x) ** 2 +
        (point1.y - point2.y) ** 2
    )


# ============================================================
# BODY SHAPE ANALYSIS
# ============================================================

def analyze_body_photo(image_path):

    image = cv2.imread(image_path)

    if image is None:

        return {
            "success": False,
            "message": "Could not read the uploaded image."
        }


    image_rgb = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2RGB
    )


    mp_image = mp.Image(
        image_format=mp.ImageFormat.SRGB,
        data=image_rgb
    )


    # ========================================================
    # DETECT POSE
    # ========================================================

    with PoseLandmarker.create_from_options(
        options
    ) as landmarker:

        result = landmarker.detect(mp_image)


    # ========================================================
    # CHECK PERSON
    # ========================================================

    if not result.pose_landmarks:

        return {
            "success": False,
            "message": (
                "No clear full-body pose was detected. "
                "Please upload a clear front-facing full-body photo."
            )
        }


    landmarks = result.pose_landmarks[0]


    # ========================================================
    # IMPORTANT LANDMARKS
    # ========================================================

    left_shoulder = landmarks[11]
    right_shoulder = landmarks[12]

    left_hip = landmarks[23]
    right_hip = landmarks[24]

    left_elbow = landmarks[13]
    right_elbow = landmarks[14]


    # ========================================================
    # VISIBILITY
    # ========================================================

    important_points = [
        left_shoulder,
        right_shoulder,
        left_hip,
        right_hip
    ]


    for point in important_points:

        if point.visibility < 0.5:

            return {
                "success": False,
                "message": (
                    "Your body is not clearly visible. "
                    "Please upload a clear front-facing "
                    "full-body photo."
                )
            }


    # ========================================================
    # PROPORTIONS
    # ========================================================

    shoulder_width = distance(
        left_shoulder,
        right_shoulder
    )


    hip_width = distance(
        left_hip,
        right_hip
    )


    if shoulder_width <= 0 or hip_width <= 0:

        return {
            "success": False,
            "message": "Unable to analyse your body shape."
        }


    shoulder_hip_ratio = (
        shoulder_width / hip_width
    )


    # ========================================================
    # TORSO
    # ========================================================

    shoulder_y = (
        left_shoulder.y +
        right_shoulder.y
    ) / 2


    hip_y = (
        left_hip.y +
        right_hip.y
    ) / 2


    torso_length = abs(
        hip_y - shoulder_y
    )


    # ========================================================
    # ARM POSITION
    #
    # Used only as a supporting signal so different poses
    # don't automatically produce the same result.
    # ========================================================

    elbow_width = distance(
        left_elbow,
        right_elbow
    )


    # ========================================================
    # SHAPE SCORES
    # ========================================================

    scores = {
        "Rectangle": 0,
        "Hourglass": 0,
        "Pear": 0,
        "Inverted Triangle": 0,
        "Apple": 0
    }


    # ========================================================
    # PEAR
    # ========================================================

    if shoulder_hip_ratio < 0.90:

        scores["Pear"] += 80

    elif shoulder_hip_ratio < 0.96:

        scores["Pear"] += 55


    # ========================================================
    # INVERTED TRIANGLE
    # ========================================================

    elif shoulder_hip_ratio > 1.25:

        scores["Inverted Triangle"] += 80

    elif shoulder_hip_ratio > 1.10:

        scores["Inverted Triangle"] += 60

    elif shoulder_hip_ratio > 1.05:

        scores["Inverted Triangle"] += 35


    # ========================================================
    # BALANCED SHOULDERS + HIPS
    # ========================================================

    if 0.96 <= shoulder_hip_ratio <= 1.04:

        scores["Rectangle"] += 50
        scores["Hourglass"] += 40


    # ========================================================
    # HOURGLASS
    #
    # A balanced shoulder/hip structure receives an hourglass
    # score. The algorithm deliberately calls this an estimate.
    # ========================================================

    if 0.94 <= shoulder_hip_ratio <= 1.06:

        scores["Hourglass"] += 30


    # ========================================================
    # RECTANGLE
    # ========================================================

    if 0.94 <= shoulder_hip_ratio <= 1.06:

        if torso_length >= 0.18:

            scores["Rectangle"] += 25


    # ========================================================
    # APPLE
    #
    # Conservative estimate because pose landmarks cannot
    # directly measure waist circumference.
    # ========================================================

    if (
        0.96 <= shoulder_hip_ratio <= 1.08
        and torso_length < 0.18
    ):

        scores["Apple"] += 45


    # ========================================================
    # POSE SUPPORT
    #
    # Very wide elbow placement can indicate arms being
    # held away from the body, so it is given only a small
    # influence.
    # ========================================================

    if elbow_width > shoulder_width * 0.95:

        scores["Inverted Triangle"] += 5


    # ========================================================
    # FINAL SHAPE
    # ========================================================

    body_shape = max(
        scores,
        key=scores.get
    )


    # ========================================================
    # FALLBACK
    # ========================================================

    if scores[body_shape] == 0:

        body_shape = "Rectangle"


    # ========================================================
    # CLEAN USER-FACING RESPONSE
    # ========================================================

    return {
        "success": True,
        "body_shape": body_shape,
        "message": "AI-assisted body shape estimate"
    }