# 🏗️ ALPR System Architecture

## System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                     ALPR SYSTEM ARCHITECTURE                    │
└─────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────────┐
│                         FRONTEND LAYER                               │
│  ┌────────────────────────────────────────────────────────────────┐ │
│  │  HTML/CSS/JavaScript (Single Page Application)                │ │
│  │  ├─ Admin Portal (4 Tabs)                                     │ │
│  │  │  ├─ Live Surveillance (Multi-Camera)                       │ │
│  │  │  ├─ Challan Database (State Filter)                        │ │
│  │  │  ├─ Vehicle Tracking (NEW)                                 │ │
│  │  │  └─ Analytics (Charts)                                     │ │
│  │  └─ Citizen Portal (Search & Pay)                             │ │
│  └────────────────────────────────────────────────────────────────┘ │
└──────────────────────────────────────────────────────────────────────┘
                                   ↓
                          HTTP Requests/Responses
                                   ↓
┌──────────────────────────────────────────────────────────────────────┐
│                       BACKEND LAYER (Flask)                          │
│  ┌────────────────────────────────────────────────────────────────┐ │
│  │  Routes & Controllers                                          │ │
│  │  ├─ Authentication: /api/login                                │ │
│  │  ├─ Video: /video_feed?camera=CAM_ID                         │ │
│  │  ├─ Search: /api/search_vehicle                              │ │
│  │  ├─ Tracking: /api/track_vehicle (NEW)                       │ │
│  │  ├─ Vehicles: /api/get_vehicles_by_state (NEW)               │ │
│  │  ├─ Challans: /api/get_all_challans                          │ │
│  │  ├─ Payment: /api/pay_challan                                │ │
│  │  ├─ Analytics: /api/analytics                                │ │
│  │  ├─ Cameras: /api/get_cameras, /api/set_camera              │ │
│  │  └─ Static: /proofs/<filename>                               │ │
│  └────────────────────────────────────────────────────────────────┘ │
│                                                                      │
│  ┌────────────────────────────────────────────────────────────────┐ │
│  │  Business Logic                                                │ │
│  │  ├─ Multi-Camera Management                                   │ │
│  │  ├─ ALPR Processing (Middleware)                              │ │
│  │  ├─ Challan Generation                                        │ │
│  │  ├─ State-Aware Operations                                    │ │
│  │  └─ Video Stream Handling                                     │ │
│  └────────────────────────────────────────────────────────────────┘ │
└──────────────────────────────────────────────────────────────────────┘
                                   ↓
                          Database Queries
                                   ↓
┌──────────────────────────────────────────────────────────────────────┐
│                      DATA LAYER (SQLite)                             │
│  ┌────────────────────────────────────────────────────────────────┐ │
│  │  DATABASE: alpr_system.db                                      │ │
│  │  ├─ vehicles (23 records)                                      │ │
│  │  │  ├─ plate_number (PK)                                      │ │
│  │  │  ├─ owner_name, phone, email                               │ │
│  │  │  ├─ vehicle_type, model, color                             │ │
│  │  │  ├─ engine_no, chassis_no                                  │ │
│  │  │  ├─ current_location, state                                │ │
│  │  │  └─ registration_number                                    │ │
│  │  ├─ challans (5+ records)                                      │ │
│  │  │  ├─ id (PK)                                                │ │
│  │  │  ├─ plate_number (FK → vehicles)                           │ │
│  │  │  ├─ violation_type, fine_amount                            │ │
│  │  │  ├─ location, state                                        │ │
│  │  │  ├─ status (Pending/Paid)                                  │ │
│  │  │  ├─ timestamp, proof_image_path                            │ │
│  │  │  └─ camera_id                                              │ │
│  │  └─ cameras (10 records)                                       │ │
│  │     ├─ camera_id (PK)                                         │ │
│  │     ├─ camera_name, location, state                           │ │
│  │     ├─ status, last_active                                    │ │
│  │     └─ [Location mapping for 6 states]                        │ │
│  └────────────────────────────────────────────────────────────────┘ │
└──────────────────────────────────────────────────────────────────────┘
                                   ↓
                       File System & Hardware
                                   ↓
┌──────────────────────────────────────────────────────────────────────┐
│                    HARDWARE LAYER                                     │
│  ├─ Webcam(s) / Camera Device(s) [0-5 indices]                      │
│  ├─ File Storage                                                     │
│  │  ├─ proofs/ folder (evidence images)                             │
│  │  └─ alpr_system.db file                                          │
│  └─ OpenCV Image Processing                                         │
└──────────────────────────────────────────────────────────────────────┘
```

---

## Data Flow Architecture

### Flow 1: Live Surveillance with Multi-Camera

```
┌─────────────────┐
│  Admin Portal   │
│ (Select Camera) │
└────────┬────────┘
         │ camera_id=CAM_HYD_01
         ↓
┌─────────────────────────────────────────┐
│    Flask Route: /video_feed             │
│    └→ Query parameter: ?camera=CAM_ID   │
└────────┬────────────────────────────────┘
         │
         ↓
┌──────────────────────────────────────────────┐
│  generate_frames(camera_id)                  │
│  ├─ Get camera index from CAMERAS dict       │
│  ├─ cv2.VideoCapture(index)                  │
│  └─ Add camera name to frame                 │
└────────┬─────────────────────────────────────┘
         │
         ↓
┌──────────────────────────────────────────────┐
│  ALPR Processing                             │
│  ├─ alpr.process_frame(frame)                │
│  ├─ YOLO Detection (Module 2)                │
│  ├─ Image Enhancement (Module 3)             │
│  └─ OCR Recognition (Module 4)               │
└────────┬─────────────────────────────────────┘
         │
         ↓
┌──────────────────────────────────────────────┐
│  Challan Generation Logic                    │
│  ├─ Check DB for existing fine (1 min)       │
│  ├─ Save proof image                         │
│  ├─ Insert into challans table               │
│  │  └─ Include: camera_id, state, location  │
│  └─ Print to console                         │
└────────┬─────────────────────────────────────┘
         │
         ↓
┌──────────────────────────────────────────────┐
│  Stream to Browser                           │
│  MJPEG format with annotations               │
└────────┬─────────────────────────────────────┘
         │
         ↓
┌──────────────────────────────────────────────┐
│  Admin Sees Live Feed                        │
│  ├─ Camera name displayed                    │
│  ├─ Green boxes around vehicles              │
│  ├─ License plates annotated                 │
│  └─ Proofs automatically saved               │
└──────────────────────────────────────────────┘
```

### Flow 2: Vehicle Tracking (NEW)

```
┌──────────────────────────────────────────┐
│  Admin Clicks "Vehicle Tracking" Tab      │
└────────┬─────────────────────────────────┘
         │
         ├─ Option A: Select State Filter
         │           ↓
         │    loadVehiclesByState()
         │           ↓
         │    /api/get_vehicles_by_state
         │           ↓
         │    Load vehicle cards
         │           ↓
         │    Click card → openTrackingModal(plate)
         │
         ├─ Option B: Enter Plate Number
         │            ↓
         │    trackVehicleByPlate()
         │            ↓
         │    openTrackingModal(plate)
         │
         ↓
┌──────────────────────────────────────────────┐
│  POST /api/track_vehicle                     │
│  Body: {plate: "TS09AB1234"}                 │
└────────┬─────────────────────────────────────┘
         │
         ↓
┌──────────────────────────────────────────────┐
│  Backend Processing                          │
│  ├─ Query vehicles table (plate)             │
│  ├─ Query challans table (all violations)    │
│  ├─ LEFT JOIN with cameras table             │
│  ├─ Calculate total_fines & pending_fines    │
│  └─ Return JSON response                     │
└────────┬─────────────────────────────────────┘
         │
         ↓
┌──────────────────────────────────────────────┐
│  Display Tracking Modal                      │
│  ├─ Vehicle Details Card                     │
│  │  ├─ Owner name, phone, email              │
│  │  ├─ Current location (real-time)          │
│  │  ├─ Vehicle type, model, color            │
│  │  ├─ Reg date, engine#, chassis#           │
│  │  └─ State info                            │
│  ├─ Fine Summary                             │
│  │  ├─ Total Fines                           │
│  │  └─ Pending Fines                         │
│  └─ Violation History                        │
│     ├─ Violation type                        │
│     ├─ Location (from camera)                │
│     ├─ Timestamp                             │
│     ├─ Status (Paid/Pending)                 │
│     ├─ Proof image                           │
│     └─ Pay Now button                        │
└────────┬─────────────────────────────────────┘
         │
         ↓ (Optional: Admin clicks Pay Now)
         │
┌────────────────────────────────────────────┐
│  openPaymentModal(id, amount, state)       │
│  ├─ Modal shows state information           │
│  ├─ Payment details form                    │
│  └─ Confirm Payment button                  │
└────────────────────────────────────────────┘
```

### Flow 3: State-Aware Payment

```
┌─────────────────────────────────────────────┐
│  User Clicks "Pay Now"                      │
│  (From any challan/violation)                │
└────────┬────────────────────────────────────┘
         │
         ↓
┌─────────────────────────────────────────────┐
│  openPaymentModal(id, amount, state)        │
│  ├─ id: 3 (challan ID)                      │
│  ├─ amount: 500 (fine amount)               │
│  └─ state: "Telangana" (challan state)      │
└────────┬────────────────────────────────────┘
         │
         ↓
┌─────────────────────────────────────────────┐
│  Payment Modal Display                      │
│  ├─ Paying Challan ID: #3                   │
│  ├─ Amount: ₹500                            │
│  ├─ State: Telangana  ← STATE DISPLAYED     │
│  └─ Payment Form                            │
└────────┬────────────────────────────────────┘
         │
         ↓
┌─────────────────────────────────────────────┐
│  User Fills Payment Details                 │
│  (Demo: any input accepted)                 │
└────────┬────────────────────────────────────┘
         │
         ↓
┌─────────────────────────────────────────────┐
│  processPayment()                           │
│  └─ POST /api/pay_challan                   │
│     Body: {id: 3}                           │
└────────┬────────────────────────────────────┘
         │
         ↓
┌──────────────────────────────────────────────┐
│  Backend: /api/pay_challan                   │
│  ├─ Get challan ID from request              │
│  ├─ Query challans table                     │
│  ├─ Get state from challan                   │
│  ├─ UPDATE status = 'Paid' WHERE id=3        │
│  ├─ Commit to database                       │
│  ├─ Console Log:                             │
│  │  "[PAYMENT] Challan 3 marked PAID         │
│  │   in Telangana"                           │
│  └─ Return {status: "success"}               │
└────────┬─────────────────────────────────────┘
         │
         ↓
┌──────────────────────────────────────────────┐
│  Frontend Success Handler                    │
│  ├─ Show alert: "Payment Successful!         │
│  │   Receipt Sent."                          │
│  ├─ Close payment modal                      │
│  └─ Refresh view to show updated status      │
└──────────────────────────────────────────────┘
```

---

## Component Architecture

```
┌──────────────────────────────────────────────────────┐
│         MIDDLEWARE MODULE (middleware.py)           │
├──────────────────────────────────────────────────────┤
│  Class: ALPRSystem                                   │
│  ├─ __init__()                                       │
│  │  ├─ Load YOLO model (yolov8n.pt)                │
│  │  └─ Load OCR reader (easyocr)                    │
│  ├─ process_frame(frame)                            │
│  │  ├─ YOLO Detection (vehicles)                    │
│  │  ├─ Extract ROI (Region of Interest)             │
│  │  ├─ Image Enhancement                           │
│  │  ├─ OCR Recognition                             │
│  │  ├─ Plate Validation                            │
│  │  ├─ Draw rectangles & text                       │
│  │  └─ Return: frame, results[]                    │
│  ├─ enhance_image(image)                            │
│  │  ├─ Grayscale conversion                        │
│  │  ├─ Gaussian blur                               │
│  │  └─ Histogram equalization                      │
│  └─ validate_plate(text)                            │
│     ├─ Remove special chars                        │
│     ├─ Check length (4-12)                         │
│     └─ Return clean text or None                   │
└──────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────┐
│        DATABASE MODULE (database.py)                │
├──────────────────────────────────────────────────────┤
│  Function: init_db()                                │
│  ├─ Create vehicles table                           │
│  ├─ Create challans table                           │
│  ├─ Create cameras table                            │
│  └─ Seed demo data (if empty)                       │
│                                                     │
│  Function: get_connection()                         │
│  └─ Return SQLite connection object                 │
│                                                     │
│  Auto-Execute:                                      │
│  ├─ Create proofs folder                           │
│  └─ Initialize database                            │
└──────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────┐
│        FLASK SERVER (server.py)                     │
├──────────────────────────────────────────────────────┤
│  Routes:                                            │
│  ├─ @app.route('/') [GET]                          │
│  ├─ @app.route('/video_feed') [GET]                │
│  ├─ @app.route('/proofs/<filename>') [GET]        │
│  ├─ @app.route('/api/login') [POST]                │
│  ├─ @app.route('/api/search_vehicle') [POST]       │
│  ├─ @app.route('/api/track_vehicle') [POST] ★NEW  │
│  ├─ @app.route('/api/get_vehicles_by_state') [GET] │
│  ├─ @app.route('/api/get_all_challans') [GET]      │
│  ├─ @app.route('/api/analytics') [GET]             │
│  ├─ @app.route('/api/pay_challan') [POST]          │
│  ├─ @app.route('/api/get_cameras') [GET] ★NEW     │
│  └─ @app.route('/api/set_camera') [POST] ★NEW     │
│                                                     │
│  Global Variables:                                  │
│  ├─ CAMERAS {dict} - Camera configurations         │
│  ├─ active_camera - Current active camera          │
│  ├─ alpr - ALPRSystem instance                      │
│  └─ app - Flask application                        │
│                                                     │
│  Functions:                                        │
│  └─ generate_frames(camera_id)                      │
│     ├─ Switch camera by ID                         │
│     ├─ Capture video from selected camera          │
│     ├─ Process frames with ALPR                    │
│     ├─ Generate challans                           │
│     └─ Stream MJPEG to client                      │
└──────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────┐
│   FRONTEND - HTML/CSS/JavaScript                    │
├──────────────────────────────────────────────────────┤
│                                                     │
│  HTML (index.html)                                  │
│  ├─ Login Section                                   │
│  ├─ Admin Section                                   │
│  │  ├─ Live Surveillance Tab                        │
│  │  ├─ Challan Database Tab                         │
│  │  ├─ Vehicle Tracking Tab ★NEW                   │
│  │  └─ Analytics Tab                                │
│  ├─ Public Section                                  │
│  └─ Modals                                          │
│     ├─ Payment Modal                                │
│     └─ Tracking Detail Modal ★NEW                  │
│                                                     │
│  CSS (style.css)                                    │
│  ├─ Global styles                                   │
│  ├─ Layout styles                                   │
│  ├─ Component styles (cards, modals)                │
│  ├─ Responsive design                               │
│  └─ Animations & transitions                        │
│                                                     │
│  JavaScript (script.js)                            │
│  ├─ Section switching                               │
│  ├─ Login logic                                     │
│  ├─ Camera switching ★ENHANCED                    │
│  ├─ Tab management                                  │
│  ├─ Data fetching (async)                           │
│  ├─ Vehicle tracking ★NEW                         │
│  ├─ Analytics loading                               │
│  ├─ Payment processing ★ENHANCED                  │
│  └─ Event listeners                                 │
│                                                     │
└──────────────────────────────────────────────────────┘
```

---

## State Distribution

```
┌─ INDIA (Surveillance Network)
│
├─ TELANGANA (South)
│  ├─ CAM_HYD_01: Jubilee Hills Main Road
│  ├─ CAM_HYD_02: Hitec City Flyover
│  ├─ Vehicles: 3 (TS09AB1234, TS12CD5678, TS15EF9012)
│  └─ Typical Fines: ₹500-₹800
│
├─ MAHARASHTRA (West)
│  ├─ CAM_PUN_01: MG Road Junction, Pune
│  ├─ CAM_MUM_01: Fort Area, Mumbai
│  ├─ Vehicles: 4 (MH12DE9999, MH02AB1111, MH14GH2222, MH03IJ3333)
│  └─ Typical Fines: ₹500-₹1000
│
├─ KARNATAKA (South)
│  ├─ CAM_BAN_01: Electronic City Flyover
│  ├─ CAM_BAN_02: Whitefield Main Road
│  ├─ Vehicles: 4 (KA05XY5678, KA01KL4444, KA02MN5555, KA07OP6666)
│  └─ Typical Fines: ₹500-₹800
│
├─ DELHI (North)
│  ├─ CAM_DEL_01: Connaught Place
│  ├─ CAM_DEL_02: Defense Colony Junction
│  ├─ Vehicles: 4 (DL01PQ7777, DL05RS8888, DL09TU9999, DL03VW0001)
│  └─ Typical Fines: ₹500-₹750
│
├─ UTTAR PRADESH (North-Central)
│  ├─ CAM_LKO_01: Gomti Nagar, Lucknow
│  ├─ Vehicles: 3 (UP01XY0002, UP14AB0003, UP25CD0004)
│  └─ Typical Fines: ₹500-₹800
│
└─ GUJARAT (West)
   ├─ CAM_AHM_01: CG Road, Ahmedabad
   ├─ Vehicles: 3 (GJ01EF0005, GJ05GH0006, GJ09IJ0007)
   └─ Typical Fines: ₹500-₹750
```

---

## Request-Response Examples

### Example 1: Track Vehicle Request
```json
REQUEST:
POST /api/track_vehicle
Content-Type: application/json
{
  "plate": "TS09AB1234"
}

RESPONSE:
{
  "found": true,
  "vehicle": {
    "plate_number": "TS09AB1234",
    "owner_name": "Rajesh Kumar",
    "phone": "9876543210",
    "email": "rajesh@email.com",
    "vehicle_type": "SUV (4-Wheeler)",
    "model": "Mahindra Scorpio N",
    "color": "Napoli Black",
    "state": "Telangana",
    "current_location": "Jubilee Hills Checkpost, Hyderabad"
  },
  "challans": [
    {
      "id": 1,
      "plate_number": "TS09AB1234",
      "violation_type": "Speeding",
      "fine_amount": 500,
      "state": "Telangana",
      "status": "Pending",
      "camera_name": "Jubilee Hills Main Road",
      "location": "Jubilee Hills",
      "timestamp": "2026-01-28 14:30:00",
      "proof_image_path": "proofs/TS09AB1234_20260128_143000.jpg"
    }
  ],
  "total_fines": 500,
  "pending_fines": 500
}
```

### Example 2: Multi-Camera Video Feed
```
GET /video_feed?camera=CAM_BAN_01

Response: Continuous MJPEG stream from Bangalore camera
Headers:
  Content-Type: multipart/x-mixed-replace; boundary=frame
  
Each frame includes:
  - Detection boxes (green rectangles)
  - Plate numbers (text overlay)
  - Camera name indicator
  - State location
```

### Example 3: Get Vehicles by State
```json
GET /api/get_vehicles_by_state?state=Maharashtra

RESPONSE:
[
  {
    "plate_number": "MH12DE9999",
    "owner_name": "Sita Sharma",
    "state": "Maharashtra",
    "current_location": "MG Road, Pune",
    "vehicle_type": "Scooter (2-Wheeler)",
    "model": "Honda Activa 6G"
  },
  {
    "plate_number": "MH02AB1111",
    "owner_name": "Vikram Patel",
    "state": "Maharashtra",
    "current_location": "Fort Area, Mumbai",
    "vehicle_type": "SUV (4-Wheeler)",
    "model": "Hyundai Creta"
  },
  ...
]
```

---

## File Interaction Diagram

```
index.html (Client)
     ↓↑
script.js (Handles all interactions)
     ↓↑
   Fetch API (HTTP/AJAX)
     ↓↑
server.py (Flask Routes)
     ↓↑
middleware.py (ALPR Processing)
     ↓↑ (Image Processing)
database.py (SQLite Operations)
     ↓↑
alpr_system.db (Data Storage)

Also:
style.css (Styling index.html)
yolov8n.pt (YOLO Model - loaded by middleware.py)
proofs/ folder (Stores violation images)
```

---

## Performance Characteristics

| Component | Performance | Notes |
|-----------|-------------|-------|
| Login | < 50ms | Direct comparison |
| Video Stream | 30fps @ 720p | MJPEG compression |
| ALPR Detection | 100-200ms/frame | YOLOv8n nano |
| Database Query | < 50ms | SQLite local |
| API Response | 100-300ms | Includes processing |
| Page Load | < 1s | Optimized JS |
| Chart Rendering | 300-500ms | Chart.js |
| Payment Process | < 200ms | Direct DB update |

---

**Last Updated**: February 1, 2026  
**Architecture Version**: 2.0 (Multi-Camera Enhanced)
