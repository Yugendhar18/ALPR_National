from flask import Flask, render_template, Response, request, jsonify, send_from_directory
import cv2
import datetime
import os
import pandas as pd
from middleware import ALPRSystem
from database import get_connection, init_db

app = Flask(__name__)

# --- 1. AUTOMATIC SETUP ---
# Initialize System
alpr = ALPRSystem()
init_db()

# AUTO-CREATE PROOFS FOLDER
if not os.path.exists("proofs"):
    os.makedirs("proofs")
    print("[INFO] 'proofs' folder created successfully.")

# Camera sources (can be webcam or video file path)
CAMERAS = {
    "CAM_HYD_01": {"index": 0, "name": "Jubilee Hills Main Road - Hyderabad", "state": "Telangana"},
    "CAM_HYD_02": {"index": 1, "name": "Hitec City Flyover - Hyderabad", "state": "Telangana"},
    "CAM_PUN_01": {"index": 2, "name": "MG Road Junction - Pune", "state": "Maharashtra"},
    "CAM_BAN_01": {"index": 3, "name": "Electronic City - Bangalore", "state": "Karnataka"},
    "CAM_DEL_01": {"index": 4, "name": "Connaught Place - Delhi", "state": "Delhi"},
    "CAM_LKO_01": {"index": 5, "name": "Gomti Nagar - Lucknow", "state": "Uttar Pradesh"},
}

# Track which camera is active
active_camera = "CAM_HYD_01"

def generate_frames(camera_id="CAM_HYD_01"):
    """
    Video Streaming & Automatic Challan Generation Logic with Multi-Camera Support.
    """
    global active_camera
    active_camera = camera_id
    
    # Get camera index from CAMERAS dict
    cam_info = CAMERAS.get(camera_id, CAMERAS["CAM_HYD_01"])
    cap = cv2.VideoCapture(cam_info["index"])  # Can be 0, 1, 2... or video file path
    
    if not cap.isOpened():
        print(f"[ERROR] Cannot open camera: {camera_id}")
        return
    
    while True:
        success, frame = cap.read()
        if not success:
            break
        
        # Add camera name to frame
        cv2.putText(frame, f"📹 {cam_info['name']}", (10, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        # 1. AI Processing (Detect Plates)
        annotated_frame, results = alpr.process_frame(frame)

        # 2. Logic: Capture Proof & Charge Challan
        for res in results:
            plate = res['plate']
            
            # Check Database: Has this car been fined in the last 1 minute?
            conn = get_connection()
            c = conn.cursor()
            c.execute("SELECT * FROM challans WHERE plate_number=? AND timestamp > datetime('now', '-1 minute')", (plate,))
            existing_fine = c.fetchone()
            
            if not existing_fine:
                # --- CAPTURE EVIDENCE ---
                timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
                filename = f"{plate}_{timestamp}.jpg"
                filepath = os.path.join("proofs", filename)
                
                # SAVE THE FULL FRAME with detection box
                cv2.imwrite(filepath, annotated_frame)
                print(f"[EVIDENCE] Captured proof for {plate} from {camera_id}: {filepath}")

                # --- CHARGE CHALLAN ---
                c.execute("""INSERT INTO challans 
                          (plate_number, violation_type, fine_amount, location, state, status, timestamp, proof_image_path, camera_id) 
                          VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""", 
                          (plate, "Auto-Surveillance", 500, cam_info['name'], cam_info['state'], "Pending", datetime.datetime.now(), filepath, camera_id))
                conn.commit()
                print(f"[CHALLAN] Generated for {plate} at Camera {camera_id}")
            
            conn.close()

        # 3. Stream Video to Browser
        ret, buffer = cv2.imencode('.jpg', annotated_frame)
        frame_bytes = buffer.tobytes()
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')

# --- ROUTES ---

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/video_feed')
def video_feed():
    camera_id = request.args.get('camera', 'CAM_HYD_01')
    return Response(generate_frames(camera_id), mimetype='multipart/x-mixed-replace; boundary=frame')

# Route to display the Proof Images in HTML
@app.route('/proofs/<path:filename>')
def serve_proof(filename):
    return send_from_directory('proofs', filename)

# --- API ENDPOINTS (For Frontend Data) ---

@app.route('/api/login', methods=['POST'])
def login():
    try:
        data = request.get_json(force=True) 
        username = data.get('username')
        password = data.get('password')
        
        print(f"[DEBUG] Login Attempt: User={username}, Pass={password}")

        if username == 'admin' and password == 'admin':
            return jsonify({"status": "success", "role": "admin"})
        
        return jsonify({"status": "fail", "message": "Invalid credentials"}), 401
        
    except Exception as e:
        print(f"[ERROR] Login Failed: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/api/search_vehicle', methods=['POST'])
def search_vehicle():
    try:
        data = request.get_json(force=True)
        plate = data['plate'].upper()
        conn = get_connection()
        
        # Fetch FULL Vehicle Details
        v_df = pd.read_sql("SELECT * FROM vehicles WHERE plate_number=?", conn, params=(plate,))
        
        if v_df.empty:
            conn.close()
            return jsonify({"found": False})
        
        vehicle = v_df.iloc[0].to_dict()
        
        # Fetch Challans
        c_df = pd.read_sql("SELECT * FROM challans WHERE plate_number=?", conn, params=(plate,))
        challans = c_df.to_dict(orient='records')
        conn.close()
        
        return jsonify({
            "found": True, 
            "vehicle": vehicle, 
            "challans": challans
        })
    except Exception as e:
        print(f"Error: {e}")
        return jsonify({"found": False})

@app.route('/api/get_all_challans')
def get_all_challans():
    state = request.args.get('state')
    conn = get_connection()
    
    query = "SELECT * FROM challans ORDER BY timestamp DESC"
    params = ()
    if state and state != "All India":
        query = "SELECT * FROM challans WHERE state=? ORDER BY timestamp DESC"
        params = (state,)
        
    df = pd.read_sql(query, conn, params=params)
    conn.close()
    return jsonify(df.to_dict(orient='records'))

@app.route('/api/analytics')
def get_analytics():
    conn = get_connection()
    
    # 1. Stats by State
    df_state = pd.read_sql("SELECT state, COUNT(*) as count FROM challans GROUP BY state", conn)
    state_data = df_state.set_index('state')['count'].to_dict()
    
    # 2. Stats by Violation Type
    df_type = pd.read_sql("SELECT violation_type, COUNT(*) as count FROM challans GROUP BY violation_type", conn)
    type_data = df_type.set_index('violation_type')['count'].to_dict()
    
    # 3. Stats by Status (Paid vs Pending)
    df_status = pd.read_sql("SELECT status, COUNT(*) as count FROM challans GROUP BY status", conn)
    status_data = df_status.set_index('status')['count'].to_dict()
    
    conn.close()
    return jsonify({"states": state_data, "types": type_data, "status": status_data})

# NEW: Vehicle Tracking API
@app.route('/api/track_vehicle', methods=['POST'])
def track_vehicle():
    """Get comprehensive vehicle tracking info"""
    try:
        data = request.get_json(force=True)
        plate = data['plate'].upper()
        conn = get_connection()
        
        # Fetch Vehicle Details
        v_df = pd.read_sql("SELECT * FROM vehicles WHERE plate_number=?", conn, params=(plate,))
        
        if v_df.empty:
            conn.close()
            return jsonify({"found": False})
        
        vehicle = v_df.iloc[0].to_dict()
        
        # Fetch ALL Challans with camera info
        c_df = pd.read_sql("""
            SELECT c.*, cam.camera_name 
            FROM challans c 
            LEFT JOIN cameras cam ON c.camera_id = cam.camera_id 
            WHERE c.plate_number=? 
            ORDER BY c.timestamp DESC
        """, conn, params=(plate,))
        challans = c_df.to_dict(orient='records') if not c_df.empty else []
        
        conn.close()
        
        return jsonify({
            "found": True, 
            "vehicle": vehicle, 
            "challans": challans,
            "total_fines": sum([c['fine_amount'] for c in challans]),
            "pending_fines": sum([c['fine_amount'] for c in challans if c['status'] == 'Pending'])
        })
    except Exception as e:
        print(f"Error in track_vehicle: {e}")
        return jsonify({"found": False, "error": str(e)})

# NEW: Get all cameras
@app.route('/api/get_cameras')
def get_cameras():
    """Return all available cameras"""
    return jsonify(CAMERAS)

# NEW: Update active camera
@app.route('/api/set_camera', methods=['POST'])
def set_camera():
    global active_camera
    data = request.get_json(force=True)
    camera_id = data.get('camera_id')
    if camera_id in CAMERAS:
        active_camera = camera_id
        return jsonify({"status": "success", "active_camera": camera_id})
    return jsonify({"status": "fail"}), 400

# NEW: Get vehicles by state (for tracking)
@app.route('/api/get_vehicles_by_state')
def get_vehicles_by_state():
    state = request.args.get('state')
    conn = get_connection()
    
    if state and state != "All India":
        v_df = pd.read_sql("SELECT * FROM vehicles WHERE state=? ORDER BY owner_name", conn, params=(state,))
    else:
        v_df = pd.read_sql("SELECT * FROM vehicles ORDER BY state, owner_name", conn)
    
    conn.close()
    return jsonify(v_df.to_dict(orient='records'))

# Route to Process Payment (Update DB) - State-aware
@app.route('/api/pay_challan', methods=['POST'])
def pay_challan():
    try:
        challan_id = request.json['id']
        conn = get_connection()
        
        # Get challan state
        c = conn.cursor()
        c.execute("SELECT state FROM challans WHERE id=?", (challan_id,))
        result = c.fetchone()
        
        if result:
            state = result[0]
            c.execute("UPDATE challans SET status='Paid' WHERE id=?", (challan_id,))
            conn.commit()
            print(f"[PAYMENT] Challan {challan_id} marked PAID in {state}")
        
        conn.close()
        return jsonify({"status": "success"})
    except Exception as e:
        print(f"[ERROR] Payment processing failed: {e}")
        return jsonify({"status": "fail", "error": str(e)}), 500

if __name__ == '__main__':
    # Threaded=True is important for simultaneous video streaming + handling requests
    app.run(debug=True, threaded=True, host='0.0.0.0', port=5000)