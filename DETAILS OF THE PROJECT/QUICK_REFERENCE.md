# 🚗 ALPR System - Quick Reference Guide

## Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the Server
```bash
python server.py
```

### 3. Access the Application
```
Browser: http://localhost:5000
```

---

## 🔐 Login Credentials

| Portal | Username | Password |
|--------|----------|----------|
| Admin | admin | admin |
| Citizen | N/A | Direct search |

---

## 📹 Available Cameras

| Camera ID | Location | State | Status |
|-----------|----------|-------|--------|
| CAM_HYD_01 | Jubilee Hills Main Road | Telangana | ✅ Active |
| CAM_HYD_02 | Hitec City Flyover | Telangana | ✅ Active |
| CAM_PUN_01 | MG Road Junction | Maharashtra | ✅ Active |
| CAM_MUM_01 | Fort Area Checkpost | Maharashtra | ✅ Active |
| CAM_BAN_01 | Electronic City Flyover | Karnataka | ✅ Active |
| CAM_BAN_02 | Whitefield Main Road | Karnataka | ✅ Active |
| CAM_DEL_01 | CP Traffic Light | Delhi | ✅ Active |
| CAM_DEL_02 | Defense Colony Junction | Delhi | ✅ Active |
| CAM_LKO_01 | Gomti Nagar Main | Uttar Pradesh | ✅ Active |
| CAM_AHM_01 | CG Road Junction | Gujarat | ✅ Active |

---

## 🎯 Admin Features

### Live Surveillance
```
1. Select camera from dropdown
2. Click "Start Camera"
3. View live feed with ALPR detection
4. Green boxes = Detected vehicles
5. Click "Stop Camera" to end
```

### Challan Database
```
1. Select state filter
2. View all challans in that state
3. See violation details
4. View proof images
5. Click "Pay Now" for pending fines
```

### Vehicle Tracking
```
Option A: Browse by State
  1. Select state from dropdown
  2. Click vehicle card
  3. View full details & history

Option B: Search by Plate
  1. Enter plate number (e.g., TS09AB1234)
  2. Click "Track Vehicle"
  3. View complete tracking info
```

### Analytics
```
View 3 charts:
1. Violations by State (Bar chart)
2. Violation Types (Doughnut chart)
3. Payment Status (Pie chart)
```

---

## 👤 Citizen Features

### Search Vehicle
```
1. Click "Enter Public Portal"
2. Enter vehicle plate number
3. View vehicle details
4. See violation history
5. Pay pending fines
```

---

## 💳 Payment System

### Paying a Challan
```
1. Click "Pay Now" button (on any pending challan)
2. Enter card/UPI details
3. Note: This is a DEMO (no real payment processed)
4. Status updates to "Paid" ✓
```

### Payment State-Awareness
```
- Each challan linked to specific state
- Payment modal shows state information
- Backend logs all transactions by state
- Analytics updated automatically
```

---

## 📊 Database Tables

### vehicles
```
plate_number (PK)
owner_name
phone
email
vehicle_type
model
color
reg_date
engine_no
chassis_no
current_location
state
registration_number
```

### challans
```
id (PK)
plate_number (FK)
violation_type
fine_amount
location
state
status (Pending/Paid)
timestamp
proof_image_path
camera_id
```

### cameras
```
camera_id (PK)
camera_name
location
state
status
last_active
```

---

## 🔌 API Endpoints

### Authentication
```
POST /api/login
Body: {username, password}
Returns: {status, role}
```

### Video Streaming
```
GET /video_feed?camera=CAM_ID
Returns: MJPEG stream
```

### Vehicle Operations
```
POST /api/search_vehicle
Body: {plate}
Returns: {found, vehicle, challans}

POST /api/track_vehicle
Body: {plate}
Returns: {found, vehicle, challans, total_fines, pending_fines}

GET /api/get_vehicles_by_state?state=STATE_NAME
Returns: [{vehicle}, ...]
```

### Challan Operations
```
GET /api/get_all_challans?state=STATE_NAME
Returns: [{challan}, ...]

POST /api/pay_challan
Body: {id}
Returns: {status}
```

### Analytics
```
GET /api/analytics
Returns: {states, types, status}
```

### Camera Management
```
GET /api/get_cameras
Returns: {CAMERAS object}

POST /api/set_camera
Body: {camera_id}
Returns: {status, active_camera}
```

---

## 📁 Project Structure

```
MajorProject_ALPR/
├── database.py           # SQLite setup + dummy data
├── middleware.py         # ALPR engine (YOLO + OCR)
├── server.py             # Flask backend
├── requirements.txt      # Dependencies
├── yolov8n.pt           # YOLO model file
├── proofs/              # Violation evidence folder
├── static/
│   ├── script.js        # JavaScript logic
│   └── style.css        # Styling
├── templates/
│   └── index.html       # HTML interface
└── UPDATES_SUMMARY.md   # This documentation
```

---

## 🛠️ Configuration

### Change Camera Index
Edit `server.py` CAMERAS dict:
```python
CAMERAS = {
    "CAM_HYD_01": {"index": 0, ...},  # Change 0 to your webcam index
    ...
}
```

### Database File
Default: `alpr_system.db` (auto-created)

### Flask Settings
```python
app.run(debug=True, threaded=True, host='0.0.0.0', port=5000)
```

---

## 📊 Sample Test Plate Numbers

| State | Plate | Owner |
|-------|-------|-------|
| Telangana | TS09AB1234 | Rajesh Kumar |
| Telangana | TS12CD5678 | Priya Reddy |
| Maharashtra | MH12DE9999 | Sita Sharma |
| Maharashtra | MH02AB1111 | Vikram Patel |
| Karnataka | KA05XY5678 | Arjun Reddy |
| Karnataka | KA01KL4444 | Ramesh Kumar |
| Delhi | DL01PQ7777 | Mohit Singh |
| Delhi | DL05RS8888 | Anjali Verma |
| Uttar Pradesh | UP01XY0002 | Rajendra Sharma |
| Gujarat | GJ01EF0005 | Karan Desai |

---

## 🐛 Troubleshooting

### "Cannot connect to server"
```
✓ Make sure python server.py is running
✓ Check if port 5000 is available
✓ Try: http://localhost:5000
```

### Camera not working
```
✓ Check if webcam is connected
✓ Try different camera index (0, 1, 2...)
✓ Verify OpenCV can access camera
```

### ALPR not detecting plates
```
✓ This is a demo using generic YOLO model
✓ For real plates, use custom-trained model on license plates
✓ Improve lighting and camera angle
```

### Database issues
```
✓ Delete alpr_system.db to reset
✓ Restart server to reinitialize
✓ Check file permissions in folder
```

---

## 📈 Performance Tips

1. **Video Streaming**: Lower resolution for faster streaming
2. **ALPR Processing**: Use GPU if available (set gpu=True in middleware.py)
3. **Database**: Add indexes for frequently queried columns
4. **Caching**: Cache analytics results
5. **Async**: Use async/await for long operations

---

## 🔐 Security Notes

⚠️ **DEMO MODE SECURITY ISSUES**:
- Hardcoded admin credentials
- No HTTPS
- No rate limiting
- No CSRF protection
- Plain text payment info

For production, implement:
- JWT authentication
- SSL/TLS encryption
- Rate limiting
- Input validation
- CORS policies
- Audit logging

---

## 📝 Making Changes

### Adding a New State
1. Add vehicles to `database.py` seed data
2. Add cameras to cameras seed data
3. Update state options in HTML dropdowns
4. Test with citizen and admin portal

### Adding a New Camera
```python
# In server.py CAMERAS dict
"CAM_NEW_01": {
    "index": 6,
    "name": "New Location",
    "state": "New State"
}
```

### Changing Fine Amounts
```python
# In server.py generate_frames()
c.execute("""INSERT INTO challans ...""", 
    (plate, "Auto-Surveillance", 500, ...))  # Change 500 to desired amount
```

---

## 🎓 Learning Resources

- **OpenCV**: Computer vision library for image processing
- **YOLO**: Real-time object detection
- **EasyOCR**: Text recognition from images
- **Flask**: Python web framework
- **SQLite**: Embedded SQL database

---

## 📞 Support

For issues or questions:
1. Check UPDATES_SUMMARY.md for detailed documentation
2. Review error messages in terminal
3. Check browser console for JS errors
4. Verify all files are in correct locations

---

**Version**: 2.0  
**Last Updated**: February 1, 2026  
**Status**: ✅ Ready for Testing
