from flask import Flask, jsonify, request, Response, send_from_directory
from flask_cors import CORS
import cv2
import logging
from vision_manager import MultiCameraManager
from db_config import get_connection
import os
import time
import torch

# ABSOLUTE PATHS
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_FOLDER = os.path.join(BASE_DIR, 'frontend', 'dist')

app = Flask(__name__)
CORS(app)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# --- SMARTPARK MULTI-SYSTEM ---
manager = MultiCameraManager()

# Default Video for College (Demo)
video_path = os.path.abspath(os.path.join(BASE_DIR, "../../../parking-space-detection-main/carPark.mp4"))

# Add Cameras (Real world would be RTSP URLs like "rtsp://user:pass@192.168.1.100")
# For the demo, we'll use the same video source for 2 virtual cameras
manager.add_camera("01", video_path, pos_file='CarParkPos', mode='both')
manager.add_camera("02", video_path, pos_file=None, mode='alpr') # Just an Entry ALPR cam

# GPU INFO
device = 'cuda' if torch.cuda.is_available() else 'cpu'
print(f"\n🚀 SMARTPARK PRO: MULTI-CAM INITIALIZED ON {device.upper()}\n")

# --- API ---
@app.route('/api/status')
def get_status():
    stats, plates = manager.get_all_stats()
    return jsonify({
        "success": True,
        "stats": stats,
        "recent_plates": plates
    })

@app.route('/api/slots')
def get_slots():
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM parking_slots")
        slots = cursor.fetchall()
        cursor.close()
        conn.close()
        return jsonify({"success": True, "data": slots})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

@app.route('/api/check_in', methods=['POST'])
def check_in():
    data = request.json
    plate = data.get('plate_number')
    if not plate: return jsonify({"success": False, "error": "Plate number required"})
    
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        # Find first free slot
        cursor.execute("SELECT slot_id FROM parking_slots WHERE is_occupied = 0 LIMIT 1")
        slot = cursor.fetchone()
        
        if not slot:
            cursor.close()
            conn.close()
            return jsonify({"success": False, "error": "Lot is currently full (Detected by AI)"})
        
        slot_id = slot['slot_id']
        cursor.execute("UPDATE parking_slots SET is_occupied = 1, assigned_plate = %s WHERE slot_id = %s", (plate, slot_id))
        cursor.execute("INSERT INTO vehicles (plate_number, slot_id, status) VALUES (%s, %s, 'Parked')", (plate, slot_id))
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({"success": True, "slot_id": slot_id})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

@app.route('/api/check_out', methods=['POST'])
def check_out():
    data = request.json
    slot_id = data.get('slot_id')
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("UPDATE parking_slots SET is_occupied = 0, assigned_plate = NULL WHERE slot_id = %s", (slot_id,))
        cursor.execute("UPDATE vehicles SET exit_time = CURRENT_TIMESTAMP, status = 'Exited' WHERE slot_id = %s AND status = 'Parked'", (slot_id,))
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({"success": True})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

@app.route('/video_feed/<cam_id>')
def video_feed(cam_id):
    cam = manager.get_camera(cam_id)
    if not cam: return "Camera not found", 404
    
    def gen_frames():
        last_id = None
        while True:
            frame = cam.processed_frame
            if frame is not None:
                curr_id = id(frame)
                if curr_id != last_id:
                    _, buffer = cv2.imencode('.jpg', frame, [int(cv2.IMWRITE_JPEG_QUALITY), 60])
                    yield (b'--frame\r\n'
                           b'Content-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')
                    last_id = curr_id
            time.sleep(0.01)
    return Response(gen_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

# --- FRONTEND ---
@app.route('/assets/<path:path>')
def serve_assets(path):
    return send_from_directory(os.path.join(STATIC_FOLDER, 'assets'), path)

@app.route('/', defaults={'path': ''})
@app.route('/<path:path>')
def serve_react(path):
    if path != "" and os.path.exists(os.path.join(STATIC_FOLDER, path)):
        return send_from_directory(STATIC_FOLDER, path)
    return send_from_directory(STATIC_FOLDER, 'index.html')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, threaded=True)
