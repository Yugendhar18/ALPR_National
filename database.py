import sqlite3
import datetime
import os

DB_NAME = "alpr_system.db"

def init_db():
    conn = sqlite3.connect(DB_NAME, check_same_thread=False)
    c = conn.cursor()
    
    # Updated Vehicle Table with MORE details
    c.execute('''CREATE TABLE IF NOT EXISTS vehicles (
        plate_number TEXT PRIMARY KEY,
        owner_name TEXT,
        phone TEXT,
        email TEXT,
        vehicle_type TEXT,
        model TEXT,
        color TEXT,
        reg_date TEXT,
        engine_no TEXT,
        chassis_no TEXT,
        current_location TEXT,
        state TEXT,
        registration_number TEXT
    )''')
    
    # Challan Table (with state info)
    c.execute('''CREATE TABLE IF NOT EXISTS challans (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        plate_number TEXT,
        violation_type TEXT,
        fine_amount INTEGER,
        location TEXT,
        state TEXT,
        status TEXT,
        timestamp TEXT,
        proof_image_path TEXT,
        camera_id TEXT,
        FOREIGN KEY(plate_number) REFERENCES vehicles(plate_number)
    )''')

    # Camera Table (Track multiple cameras)
    c.execute('''CREATE TABLE IF NOT EXISTS cameras (
        camera_id TEXT PRIMARY KEY,
        camera_name TEXT,
        location TEXT,
        state TEXT,
        status TEXT,
        last_active TEXT
    )''')
    
    # Seed Data - Vehicles with all states
    c.execute("SELECT count(*) FROM vehicles")
    if c.fetchone()[0] == 0:
        vehicles = [
            # TELANGANA
            ("TS09AB1234", "Rajesh Kumar", "9876543210", "rajesh@email.com", "SUV (4-Wheeler)", "Mahindra Scorpio N", "Napoli Black", "2024-03-15", "MAH45678X", "CHAS98765Y", "Jubilee Hills Checkpost, Hyderabad", "Telangana", "TS-09-AB-1234"),
            ("TS12CD5678", "Priya Reddy", "9988776655", "priya@email.com", "Sedan (4-Wheeler)", "Toyota Fortuner", "Pearl White", "2023-06-20", "TOY12345X", "CHAS22334B", "Hitec City Flyover, Hyderabad", "Telangana", "TS-12-CD-5678"),
            ("TS15EF9012", "Arun Singh", "9765432109", "arun@email.com", "Bike (2-Wheeler)", "Bajaj Pulsar", "Red", "2022-12-10", "BAJ99887C", "CHAS55667D", "Ameerpet Junction, Hyderabad", "Telangana", "TS-15-EF-9012"),
            
            # MAHARASHTRA
            ("MH12DE9999", "Sita Sharma", "9112223334", "sita@email.com", "Scooter (2-Wheeler)", "Honda Activa 6G", "Pearl White", "2023-11-02", "HON22334Z", "CHAS11223A", "MG Road, Pune", "Maharashtra", "MH-12-DE-9999"),
            ("MH02AB1111", "Vikram Patel", "9876543222", "vikram@email.com", "SUV (4-Wheeler)", "Hyundai Creta", "Black", "2024-01-15", "HYU99887B", "CHAS33445E", "Fort Area, Mumbai", "Maharashtra", "MH-02-AB-1111"),
            ("MH14GH2222", "Neha Desai", "9988776644", "neha@email.com", "Sedan (4-Wheeler)", "Maruti Swift", "Silver", "2023-05-08", "MAR55667F", "CHAS66778G", "Bandra Link Road, Mumbai", "Maharashtra", "MH-14-GH-2222"),
            ("MH03IJ3333", "Arjun Verma", "9765432108", "arjun@email.com", "Auto Rickshaw (3-Wheeler)", "Tuk Tuk 3-Wheeler", "Yellow", "2022-03-22", "TUK11223H", "CHAS99001I", "Dadar Station, Mumbai", "Maharashtra", "MH-03-IJ-3333"),
            
            # KARNATAKA
            ("KA05XY5678", "Arjun Reddy", "9123456789", "arjun.reddy@email.com", "Heavy Truck", "Ashok Leyland", "Yellow", "2022-05-10", "ASH99887B", "CHAS44556C", "Electronic City Flyover, Bangalore", "Karnataka", "KA-05-XY-5678"),
            ("KA01KL4444", "Ramesh Kumar", "9988776633", "ramesh@email.com", "Taxi (4-Wheeler)", "Hyundai i10", "White", "2023-08-14", "HYU44556J", "CHAS22334K", "Whitefield Area, Bangalore", "Karnataka", "KA-01-KL-4444"),
            ("KA02MN5555", "Sunita Nair", "9876543221", "sunita@email.com", "Sedan (4-Wheeler)", "Honda Accord", "Blue", "2024-02-01", "HON77889L", "CHAS55667M", "Koramangala, Bangalore", "Karnataka", "KA-02-MN-5555"),
            ("KA07OP6666", "Rajiv Gupta", "9765432107", "rajiv@email.com", "Bike (2-Wheeler)", "Royal Enfield", "Black", "2023-09-25", "ROY33445N", "CHAS88990O", "MG Road, Bangalore", "Karnataka", "KA-07-OP-6666"),
            
            # DELHI
            ("DL01PQ7777", "Mohit Singh", "9112223333", "mohit@email.com", "SUV (4-Wheeler)", "BMW X5", "Silver", "2024-04-10", "BMW11223P", "CHAS11223Q", "Connaught Place, Delhi", "Delhi", "DL-01-PQ-7777"),
            ("DL05RS8888", "Anjali Verma", "9988776622", "anjali@email.com", "Sedan (4-Wheeler)", "Audi A4", "Black", "2023-10-05", "AUD44556R", "CHAS44556S", "Defense Colony, Delhi", "Delhi", "DL-05-RS-8888"),
            ("DL09TU9999", "Suresh Chandra", "9876543220", "suresh@email.com", "Bike (2-Wheeler)", "Hero Honda", "Red", "2022-11-12", "HER77889T", "CHAS77889U", "Lajpat Nagar, Delhi", "Delhi", "DL-09-TU-9999"),
            ("DL03VW0001", "Priya Singh", "9765432106", "priya.singh@email.com", "Auto Rickshaw (3-Wheeler)", "Bajaj Auto", "Yellow", "2023-01-20", "BAJ99001V", "CHAS99001W", "New Delhi Railway Station", "Delhi", "DL-03-VW-0001"),
            
            # UTTAR PRADESH
            ("UP01XY0002", "Rajendra Sharma", "9112223332", "rajendra@email.com", "SUV (4-Wheeler)", "Mahindra XUV", "Pearl White", "2024-05-15", "MAH22334X", "CHAS22334Y", "Connaught Circus, Lucknow", "Uttar Pradesh", "UP-01-XY-0002"),
            ("UP14AB0003", "Kavya Patel", "9988776611", "kavya@email.com", "Sedan (4-Wheeler)", "Honda City", "Champagne", "2023-07-22", "HON55667Z", "CHAS55667A", "Gomti Nagar, Lucknow", "Uttar Pradesh", "UP-14-AB-0003"),
            ("UP25CD0004", "Harsh Verma", "9876543219", "harsh@email.com", "Bike (2-Wheeler)", "TVS Apache", "Black", "2022-09-30", "TVS88990B", "CHAS88990C", "Hazratganj, Lucknow", "Uttar Pradesh", "UP-25-CD-0004"),
            
            # GUJARATI
            ("GJ01EF0005", "Karan Desai", "9112223331", "karan@email.com", "SUV (4-Wheeler)", "MG Hector", "Pearl White", "2024-06-10", "MG1123D", "CHAS11223E", "C G Road, Ahmedabad", "Gujarat", "GJ-01-EF-0005"),
            ("GJ05GH0006", "Divya Nair", "9988776600", "divya@email.com", "Sedan (4-Wheeler)", "Skoda Octavia", "White", "2023-08-18", "SKO44556F", "CHAS44556G", "Sattellite, Ahmedabad", "Gujarat", "GJ-05-GH-0006"),
            ("GJ09IJ0007", "Aditya Singh", "9876543218", "aditya@email.com", "Bike (2-Wheeler)", "Honda CB Shine", "Red", "2022-12-05", "HON77889H", "CHAS77889I", "Law Garden, Ahmedabad", "Gujarat", "GJ-09-IJ-0007"),
        ]
        c.executemany("INSERT INTO vehicles VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)", vehicles)
        conn.commit()
        print("✓ Database Updated with Full Vehicle Details from All States")
    
    # Add Camera Data
    c.execute("SELECT count(*) FROM cameras")
    if c.fetchone()[0] == 0:
        cameras = [
            ("CAM_HYD_01", "Jubilee Hills Main Road", "Jubilee Hills, Hyderabad", "Telangana", "Active", datetime.datetime.now()),
            ("CAM_HYD_02", "Hitec City Flyover", "Hitec City, Hyderabad", "Telangana", "Active", datetime.datetime.now()),
            ("CAM_PUN_01", "MG Road Junction", "MG Road, Pune", "Maharashtra", "Active", datetime.datetime.now()),
            ("CAM_MUM_01", "Fort Area Checkpost", "Fort, Mumbai", "Maharashtra", "Active", datetime.datetime.now()),
            ("CAM_BAN_01", "Electronic City Flyover", "Electronic City, Bangalore", "Karnataka", "Active", datetime.datetime.now()),
            ("CAM_BAN_02", "Whitefield Main Road", "Whitefield, Bangalore", "Karnataka", "Active", datetime.datetime.now()),
            ("CAM_DEL_01", "CP Traffic Light", "Connaught Place, Delhi", "Delhi", "Active", datetime.datetime.now()),
            ("CAM_DEL_02", "Defense Colony Junction", "Defense Colony, Delhi", "Delhi", "Active", datetime.datetime.now()),
            ("CAM_LKO_01", "Gomti Nagar Main", "Gomti Nagar, Lucknow", "Uttar Pradesh", "Active", datetime.datetime.now()),
            ("CAM_AHM_01", "CG Road Junction", "CG Road, Ahmedabad", "Gujarat", "Active", datetime.datetime.now()),
        ]
        c.executemany("INSERT INTO cameras VALUES (?,?,?,?,?,?)", cameras)
        conn.commit()
        print("✓ Camera Data Added")
    
    # Add Seed Challans
    c.execute("SELECT count(*) FROM challans")
    if c.fetchone()[0] == 0:
        challans = [
            (1, "TS09AB1234", "Speeding", 500, "Jubilee Hills Checkpost", "Telangana", "Pending", "2026-01-28 14:30:00", "proofs/TS09AB1234_20260128_143000.jpg", "CAM_HYD_01"),
            (2, "MH12DE9999", "Red Light Jump", 1000, "MG Road Junction", "Maharashtra", "Paid", "2026-01-25 10:15:00", "proofs/MH12DE9999_20260125_101500.jpg", "CAM_PUN_01"),
            (3, "KA05XY5678", "Illegal Parking", 750, "Electronic City", "Karnataka", "Pending", "2026-01-29 09:45:00", "proofs/KA05XY5678_20260129_094500.jpg", "CAM_BAN_01"),
            (4, "DL01PQ7777", "No Helmet", 500, "CP Traffic Light", "Delhi", "Pending", "2026-01-27 16:20:00", "proofs/DL01PQ7777_20260127_162000.jpg", "CAM_DEL_01"),
            (5, "UP01XY0002", "Overspeeding", 800, "Gomti Nagar Main", "Uttar Pradesh", "Pending", "2026-01-26 11:00:00", "proofs/UP01XY0002_20260126_110000.jpg", "CAM_LKO_01"),
        ]
        c.executemany("INSERT INTO challans (id, plate_number, violation_type, fine_amount, location, state, status, timestamp, proof_image_path, camera_id) VALUES (?,?,?,?,?,?,?,?,?,?)", challans)
        conn.commit()
        print("✓ Seed Challan Data Added")
        
    conn.close()

def get_connection():
    return sqlite3.connect(DB_NAME, check_same_thread=False)

if not os.path.exists("proofs"):
    os.makedirs("proofs")
init_db()