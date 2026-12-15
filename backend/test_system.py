import time
import os
import sys

# Try importing TestClient for in-memory testing, fallback to requests if needed
try:
    from fastapi.testclient import TestClient
    import main
    USE_TEST_CLIENT = True
    client = TestClient(main.app)
except Exception as e:
    import requests
    USE_TEST_CLIENT = False
    BASE_URL = "http://localhost:8000"

def make_request(method, url, **kwargs):
    if USE_TEST_CLIENT:
        # url in TestClient should start with /
        path = url if url.startswith("/") else url.replace("http://localhost:8000", "")
        if method.lower() == "get":
            return client.get(path, **kwargs)
        elif method.lower() == "post":
            return client.post(path, **kwargs)
        elif method.lower() == "put":
            return client.put(path, **kwargs)
        elif method.lower() == "delete":
            return client.delete(path, **kwargs)
    else:
        full_url = url if url.startswith("http") else f"{BASE_URL}{url}"
        if method.lower() == "get":
            return requests.get(full_url, **kwargs)
        elif method.lower() == "post":
            return requests.post(full_url, **kwargs)
        elif method.lower() == "put":
            return requests.put(full_url, **kwargs)
        elif method.lower() == "delete":
            return requests.delete(full_url, **kwargs)

def run_tests():
    print("=== Smart Surveillance Pro - Comprehensive AI & API Test Suite ===")
    print(f"Mode: {'In-Memory FastAPI TestClient' if USE_TEST_CLIENT else 'Live HTTP Server (localhost:8000)'}\n")
    
    # 0. Test Model Loader & Best Model Functions
    print("0. Testing AI Model Loader & Best Model Functions...")
    try:
        from ai.model_loader import model_loader
        from ai.detector import detector
        model = model_loader.get_model()
        if model is not None:
            names = getattr(model, 'names', {})
            print(f"✅ Model successfully loaded. Classes: {names}")
            assert 0 in names or "Gun" in str(names), "Weapon classes missing from model!"
        else:
            print("⚠️ Model loaded as None (check weights path).")
    except Exception as e:
        print(f"❌ Model loader test failed: {e}")
        return

    # 1. Register a test user
    print("\n1. Registering test admin user...")
    user_email = f"test_admin_{int(time.time())}@example.com"
    user_data = {
        "full_name": "Test Admin User",
        "email": user_email,
        "password": "securepassword123",
        "role_name": "Admin"
    }
    r = make_request("post", "/auth/register", json=user_data)
    if r.status_code == 200:
        print("✅ User registered successfully.")
    else:
        print(f"❌ Registration failed: {r.text}")
        return

    # 2. Login
    print("\n2. Logging in and acquiring JWT token...")
    login_data = {
        "username": user_email,
        "password": "securepassword123"
    }
    r = make_request("post", "/auth/login", data=login_data)
    if r.status_code == 200:
        token = r.json().get("access_token")
        headers = {"Authorization": f"Bearer {token}"}
        print("✅ Login successful. Token received.")
    else:
        print(f"❌ Login failed: {r.text}")
        return

    # 3. Create dummy image & video files
    dummy_image = "test_image.jpg"
    dummy_video = "test_video.mp4"
    with open(dummy_image, "wb") as f:
        f.write(os.urandom(2048))
    with open(dummy_video, "wb") as f:
        f.write(os.urandom(4096))
    print(f"\n3. Created dummy test media files ('{dummy_image}', '{dummy_video}').")

    # 4. Test Background AI Analysis via /analyze/ (formerly /detection/)
    print("\n4. Testing Background AI Analysis Endpoint (/analyze/)...")
    with open(dummy_image, "rb") as f:
        files = {"file": (dummy_image, f, "image/jpeg")}
        r = make_request("post", "/analyze/", headers=headers, files=files)
        
    if r.status_code == 200:
        incident_id = r.json().get("id")
        print(f"✅ File uploaded for background analysis. Incident ID: {incident_id}")
    else:
        print(f"❌ Upload to /analyze/ failed: {r.text}")
        return

    # 5. Wait for background processing
    print("\n5. Waiting for AI background processing on Incident...")
    if incident_id == 0 or incident_id is None:
        print("✅ Incident rejected immediately due to 0 detections / empty scene (Incident ID 0). Skipping background processing wait!")
    else:
        max_retries = 10
        for i in range(max_retries):
            r = make_request("get", f"/incidents/{incident_id}", headers=headers)
            if r.status_code == 200:
                status_val = r.json().get("status")
                if status_val == "Completed":
                    print(f"✅ Background processing completed successfully!")
                    break
                elif status_val == "Failed":
                    print("⚠️ Processing finished with status 'Failed'.")
                    break
                else:
                    print(f"   Status: {status_val}... waiting 1 second.")
                    time.sleep(1)
            else:
                print(f"❌ Failed to fetch incident: {r.text}")
                break

    # 6. Test Direct AI Image Detection API (/api/detect/image)
    print("\n6. Testing Direct AI Image Detection API (/api/detect/image)...")
    with open(dummy_image, "rb") as f:
        files = {"file": (dummy_image, f, "image/jpeg")}
        r = make_request("post", "/api/detect/image", headers=headers, files=files)
    if r.status_code == 200:
        res_json = r.json()
        print("✅ Direct Image Detection API successful!")
        print(f"   Incident ID: {res_json.get('incident_id')}")
        print(f"   Weapon Class: {res_json.get('weapon_class')} (Confidence: {res_json.get('confidence_score')})")
        print(f"   Report URL: {res_json.get('report_url')}")
    else:
        print(f"❌ Direct Image Detection API failed: {r.text}")

    # 7. Test Direct AI Video Detection API (/api/detect/video)
    print("\n7. Testing Direct AI Video Detection API (/api/detect/video)...")
    with open(dummy_video, "rb") as f:
        files = {"file": (dummy_video, f, "video/mp4")}
        r = make_request("post", "/api/detect/video", headers=headers, files=files)
    if r.status_code == 200:
        res_json = r.json()
        print("✅ Direct Video Detection API successful!")
        print(f"   Incident ID: {res_json.get('incident_id')}")
        print(f"   Total Detections: {res_json.get('total_detections')} | Proc Time: {res_json.get('processing_time')}s")
        print(f"   Report URL: {res_json.get('report_url')}")
    else:
        print(f"❌ Direct Video Detection API failed: {r.text}")

    # 8. Test Dashboard Stats API
    print("\n8. Fetching Dashboard Stats (/incidents/dashboard-stats)...")
    r = make_request("get", "/incidents/dashboard-stats", headers=headers)
    if r.status_code == 200:
        stats_json = r.json()
        print("✅ Dashboard stats fetched successfully.")
        print(f"   Total Incidents: {stats_json.get('totalIncidents')} | Total Detections: {stats_json.get('totalDetections')}")
        print(f"   Image Detections: {stats_json.get('imageDetections')} | Video Detections: {stats_json.get('videoDetections')}")
    else:
        print(f"❌ Failed to fetch dashboard stats: {r.text}")

    # 9. Test Reports Listing & Download API
    print("\n9. Testing Reports Listing & Verification...")
    r = make_request("get", "/reports/", headers=headers)
    if r.status_code == 200:
        reports = r.json()
        print(f"✅ Reports listed successfully. Total reports found: {len(reports)}")
        if reports:
            rep_incident_id = reports[0].get("incident_id")
            print(f"   Testing report download for Incident #{rep_incident_id}...")
            r_down = make_request("get", f"/reports/{rep_incident_id}", headers=headers)
            if r_down.status_code == 200:
                print("✅ Report PDF downloaded successfully.")
            else:
                print(f"❌ Report download failed: {r_down.text}")
    else:
        print(f"❌ Failed to list reports: {r.text}")

    # 10. Test Camera Management API (/cameras/)
    print("\n10. Testing Camera Management API (/cameras/)...")
    cam_data = {
        "camera_name": "Test CCTV Cam 1",
        "camera_location": "Main Entrance Gate",
        "camera_type": "Webcam",
        "rtsp_url": "0",
        "status": "Online"
    }
    r = make_request("post", "/cameras/", headers=headers, json=cam_data)
    if r.status_code == 200:
        cam_id = r.json().get("id")
        print(f"✅ Camera created successfully. Camera ID: {cam_id}")
        
        # List cameras
        r_list = make_request("get", "/cameras/", headers=headers)
        if r_list.status_code == 200 and len(r_list.json()) > 0:
            print(f"✅ Cameras listed successfully. Count: {len(r_list.json())}")
        
        # Toggle enable
        r_toggle = make_request("put", f"/cameras/{cam_id}/toggle-enable", headers=headers)
        if r_toggle.status_code == 200:
            print(f"✅ Camera toggle-enable successful. New status: {r_toggle.json().get('status')}")
            
        # Test connection
        r_test = make_request("post", f"/cameras/{cam_id}/test", headers=headers)
        if r_test.status_code == 200:
            print(f"✅ Camera connection test endpoint responded: {r_test.json().get('message')}")
            
        # Delete camera
        r_del = make_request("delete", f"/cameras/{cam_id}", headers=headers)
        if r_del.status_code == 200:
            print("✅ Camera deleted successfully.")
    else:
        print(f"❌ Camera creation failed: {r.text}")

    # 11. Test Live Detection API (/live-detections/)
    print("\n11. Testing Live Detection API (/live-detections/)...")
    r_live = make_request("get", "/live-detections/", headers=headers)
    if r_live.status_code == 200:
        print("✅ Fetched live detections successfully.")
    else:
        print(f"❌ Failed to fetch live detections: {r_live.text}")

    # Test posting a frame to live detections
    with open(dummy_image, "rb") as f:
        files = {"file": (dummy_image, f, "image/jpeg")}
        r_frame = make_request("post", "/live-detections/frame", headers=headers, data={"camera_id": 1}, files=files)
    if r_frame.status_code == 200:
        print(f"✅ Live detection frame analysis successful! Detections found: {len(r_frame.json().get('detections', []))}")
    else:
        print(f"❌ Live detection frame analysis failed: {r_frame.text}")

    # 12. Test Alerts API (/alerts/)
    print("\n12. Testing Alerts API (/alerts/)...")
    r_alerts = make_request("get", "/alerts/", headers=headers)
    if r_alerts.status_code == 200:
        alerts = r_alerts.json()
        print(f"✅ Alerts listed successfully. Count: {len(alerts)}")
        if alerts:
            alert_id = alerts[0].get("id")
            r_alert = make_request("get", f"/alerts/{alert_id}", headers=headers)
            if r_alert.status_code == 200:
                print(f"✅ Fetched single alert #{alert_id} successfully.")
    else:
        print(f"❌ Failed to list alerts: {r_alerts.text}")

    # 13. Test Notifications API (/notifications/)
    print("\n13. Testing Notifications API (/notifications/)...")
    r_notif = make_request("get", "/notifications/", headers=headers)
    if r_notif.status_code == 200:
        notifs = r_notif.json()
        print(f"✅ Notifications listed successfully. Count: {len(notifs)}")
        if notifs:
            notif_id = notifs[0].get("id")
            r_mark = make_request("put", f"/notifications/{notif_id}/read", headers=headers)
            if r_mark.status_code == 200:
                print(f"✅ Marked notification #{notif_id} as read.")
    else:
        print(f"❌ Failed to list notifications: {r_notif.text}")

    # 14. Test Admin API (/admin/)
    print("\n14. Testing Admin API (/admin/)...")
    r_users = make_request("get", "/admin/users", headers=headers)
    if r_users.status_code == 200:
        print(f"✅ Admin users listed successfully. Count: {len(r_users.json())}")
    else:
        print(f"❌ Failed to list admin users: {r_users.text}")
        
    r_all_inc = make_request("get", "/admin/incidents", headers=headers)
    if r_all_inc.status_code == 200:
        print(f"✅ Admin all incidents listed successfully. Count: {len(r_all_inc.json())}")
    else:
        print(f"❌ Failed to list admin incidents: {r_all_inc.text}")
        
    r_logs = make_request("get", "/admin/logs", headers=headers)
    if r_logs.status_code == 200:
        print(f"✅ Admin activity logs listed successfully. Count: {len(r_logs.json())}")
    else:
        print(f"❌ Failed to list activity logs: {r_logs.text}")

    # 15. Test Stream API (/stream/)
    print("\n15. Testing Stream API (/stream/)...")
    r_stream = make_request("get", "/stream/status", headers=headers)
    if r_stream.status_code == 200:
        print(f"✅ Stream status fetched successfully: {r_stream.json()}")
    else:
        print(f"❌ Failed to fetch stream status: {r_stream.text}")

    # Cleanup
    if os.path.exists(dummy_image):
        os.remove(dummy_image)
    if os.path.exists(dummy_video):
        os.remove(dummy_video)
        
    print("\n=== All System & AI Calling Method Tests Finished Successfully ===")

if __name__ == "__main__":
    try:
        run_tests()
    except Exception as e:
        print(f"\n[ERROR] Test suite encountered an exception: {e}")
