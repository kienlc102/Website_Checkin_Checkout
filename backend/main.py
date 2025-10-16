from fastapi import FastAPI
from fastapi.responses import HTMLResponse, StreamingResponse
import uvicorn
import sys
from pathlib import Path
import numpy as np
import cv2
import os
from pydantic import BaseModel

# Add Open Model Zoo demo path
sys.path.append("demo/face_recognition_demo/python")

from face_recognition_demo import build_argparser, FrameProcessor, draw_detections, center_crop
from images_capture import open_images_capture
from model_api.models import OutputTransform
from fastapi.middleware.cors import CORSMiddleware
import face_recognition_demo as fr_demo
import threading
from faces_database import FacesDatabase
from face_identifier import FaceIdentifier


app = FastAPI()

# Cho phép React truy cập
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# ==================== Configuration ====================
DATABASE_DIR = Path("demo/face_recognition_demo/python/database")
DATABASE_DIR.mkdir(parents=True, exist_ok=True)




# Event để báo 1 lần capture
fr_demo.capture_event = threading.Event()
# Tên người cần lưu (shared, bảo vệ bằng lock)
fr_demo.capture_name = None
fr_demo.capture_lock = threading.Lock()

# Face Recognition initialization
args = build_argparser().parse_args([
    "-i", "0",
    "-m_fd", "demo/face_recognition_demo/python/intel/face-detection-adas-0001/FP32/face-detection-adas-0001.xml",
    "-m_lm", "demo/face_recognition_demo/python/intel/landmarks-regression-retail-0009/FP32/landmarks-regression-retail-0009.xml",
    "-m_reid", "demo/face_recognition_demo/python/intel/face-reidentification-retail-0095/FP32/face-reidentification-retail-0095.xml",
    "-fg", "demo/face_recognition_demo/python/database",
    "--no_show"
])

cap = None
frame_processor = None
output_transform = None
input_crop = None
global capture_requested
capture_requested = False

global CaptureName
CaptureName = ""


# ==================== Initialization ====================
def init_pipeline():
    global cap, frame_processor, output_transform, input_crop
    if cap is None:
        cap = open_images_capture(args.input, args.loop)
        frame_processor = FrameProcessor(args)
        first_frame = cap.read()
        output_transform = OutputTransform(first_frame.shape[:2], args.output_resolution)
        input_crop = np.array(args.crop_size) if args.crop_size[0] > 0 else None


def release_pipeline():
    global cap, frame_processor, output_transform, input_crop
    if cap is not None:
        try:
            cap.release()
        except Exception:
            pass
    cap = None
    frame_processor = None
    output_transform = None
    input_crop = None


def draw_detections(frame, frame_processor, detections, output_transform, args):

    global capture_requested, CaptureName

    size = frame.shape[:2]
    frame = output_transform.resize(frame)
    for roi, landmarks, identity in zip(*detections):
        text = frame_processor.face_identifier.get_identity_label(identity.id)
        NameOnly = text
        if identity.id != FaceIdentifier.UNKNOWN_ID:
            text += ' %.2f%%' % (100.0 * (1 - identity.distance))

        xmin = max(int(roi.position[0]), 0)
        ymin = max(int(roi.position[1]), 0)
        xmax = min(int(roi.position[0] + roi.size[0]), size[1])
        ymax = min(int(roi.position[1] + roi.size[1]), size[0])
        xmin, ymin, xmax, ymax = output_transform.scale([xmin, ymin, xmax, ymax])
        cv2.rectangle(frame, (xmin, ymin), (xmax, ymax), (0, 220, 0), 2)

        face_crop = frame[ymin:ymax, xmin:xmax]
        if capture_requested:
            capture_requested = False
            if identity.id != FaceIdentifier.UNKNOWN_ID:
                CaptureName = NameOnly
                print(CaptureName)
                folder_path = "demo/face_recognition_demo/python/database/{}".format(CaptureName)
                jpg_files = [f for f in os.listdir(folder_path) if f.endswith(".jpg")]
                print("Số file JPG:", len(jpg_files))
                save_path = "demo/face_recognition_demo/python/database/{}/{}.jpg".format(CaptureName, len(jpg_files))
                cv2.imwrite(save_path, face_crop)
                print('Face image saved to {}'.format(save_path))
            else:
                PathDir = "demo/face_recognition_demo/python/database/{}".format(CaptureName)
                os.makedirs(PathDir, exist_ok=True)
                save_path = "demo/face_recognition_demo/python/database/{}/0.jpg".format(CaptureName)
                cv2.imwrite(save_path, face_crop)
                print('Face image saved to {}'.format(save_path))
                frame_processor.faces_database = FacesDatabase(args.fg, frame_processor.face_identifier,
                                            frame_processor.landmarks_detector,
                                            frame_processor.face_detector if args.run_detector else None, args.no_show)
                frame_processor.face_identifier.set_faces_database(frame_processor.faces_database)
                

        for point in landmarks:
            x = xmin + output_transform.scale(roi.size[0] * point[0])
            y = ymin + output_transform.scale(roi.size[1] * point[1])
            cv2.circle(frame, (int(x), int(y)), 1, (0, 255, 255), 2)
        textsize = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 1)[0]
        cv2.rectangle(frame, (xmin, ymin), (xmin + textsize[0], ymin - textsize[1]), (255, 255, 255), cv2.FILLED)
        cv2.putText(frame, text, (xmin, ymin), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 1)

    return frame


# ==================== Video Stream ====================
def generate_frames():
    init_pipeline()
    while True:
        frame = cap.read()
        if frame is None:
            file = cv2.imread("7e3f7a29-3230-41ed-85fa-618bfdadd82f.jpg")
            frame = file
            # continue  --- IGNORE ---

        if input_crop is not None:
            frame = center_crop(frame, input_crop)

        detections = frame_processor.process(frame)
        frame = draw_detections(frame, frame_processor, detections, output_transform, args)

        ret, buffer = cv2.imencode('.jpg', frame)
        if not ret:
            continue
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')


@app.get("/", response_class=HTMLResponse)
def menu():
    return """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <title>Face Recognition Menu</title>
        <style>
            body { font-family: Arial; text-align: center; margin-top: 30px; background-color: #f8f9fa; }
            button {
                padding: 15px 35px;
                font-size: 18px;
                margin: 10px;
                cursor: pointer;
                border-radius: 8px;
                background-color: #4CAF50;
                color: white;
                border: none;
                transition: 0.3s;
            }
            button:hover { background-color: #45a049; }
            #video-container { margin-top: 20px; }
            img { width: 640px; height: 480px; border-radius: 8px; border: 2px solid #ccc; }
        </style>
    </head>
    <body>
        <h1>Face Recognition</h1>
        <button id="startBtn">Start Recognition</button>
        <button id="stopBtn">Stop</button>
        <div id="video-container"></div>

        <script>
            const startBtn = document.getElementById("startBtn");
            const stopBtn = document.getElementById("stopBtn");
            const captureBtn = document.getElementById("captureBtn");
            const container = document.getElementById("video-container");
            let videoStarted = false;

            startBtn.onclick = () => {
                if (!videoStarted) {
                    const img = document.createElement("img");
                    img.src = "/video";
                    img.alt = "Video stream";
                    container.innerHTML = "";
                    container.appendChild(img);
                    videoStarted = true;
                }
            };

            stopBtn.onclick = () => {
                container.innerHTML = "";
                videoStarted = false;
                fetch('/stop'); // tell backend to release camera
            };

            captureBtn.onclick = async () => {
                await fetch("/capture", { method: "POST", body: JSON.stringify({ name: "NewPerson" }), headers: { "Content-Type": "application/json" } });
                alert("📸 Capture command sent to server!");
            };
        </script>
    </body>
    </html>
    """


@app.get("/video")
def video_feed():
    return StreamingResponse(generate_frames(),
                             media_type='multipart/x-mixed-replace; boundary=frame')


@app.get("/stop")
def stop_camera():
    release_pipeline()
    return {"status": "stopped"}

from fastapi import Body


class CaptureData(BaseModel):
    name: str  # chỉ nhận 1 string

@app.post("/capture")
def capture(data: CaptureData):
    # bạn có thể đánh dấu capture_requested ở đây nếu cần
    global capture_requested, CaptureName
    CaptureName = data.name
    capture_requested = True
    return {"status": "ok", "name": data.name}


# ==================== Run ====================
if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
