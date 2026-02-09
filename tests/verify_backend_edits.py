import urllib.request
import urllib.parse
import json
import sys

BASE_URL = "http://localhost:8000/api/v1"
EMAIL = "test@example.com"
PASSWORD = "password123"

def make_request(method, url, data=None, headers=None):
    if headers is None:
        headers = {}
    
    if data:
        if headers.get("Content-Type") == "application/x-www-form-urlencoded":
            data = urllib.parse.urlencode(data).encode('utf-8')
        else:
            data = json.dumps(data).encode('utf-8')
            headers["Content-Type"] = "application/json"
    
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req) as response:
            resp_body = response.read().decode('utf-8')
            return response.status, json.loads(resp_body)
    except urllib.error.HTTPError as e:
        resp_body = e.read().decode('utf-8')
        return e.code, json.loads(resp_body) if resp_body else {}
    except Exception as e:
        print(f"Request failed: {e}")
        sys.exit(1)

import time

def create_user_and_get_token():
    timestamp = int(time.time())
    email = f"test_{timestamp}@example.com"
    password = "password123"
    
    print(f"Creating user {email}...")
    
    # Signup
    status, body = make_request(
        "POST", 
        f"{BASE_URL}/auth/signup", 
        data={
            "email": email, 
            "password": password,
            "full_name": "Test User"
        },
        headers={"Content-Type": "application/json"}
    )
    
    if status == 200 and body.get("success"):
        return body["data"]["access_token"]
    
    print(f"Signup failed: {status} {body}")
    sys.exit(1)

def test_education(token):
    headers = {"Authorization": f"Bearer {token}"}
    print("\n--- Testing Education ---")
    
    # 1. Create
    data = {
        "degree": "BS Test",
        "field_of_study": "CS",
        "institution": "Test Uni",
        "location": "Test City",
        "start_year": 2020,
        "end_year": 2024
    }
    status, body = make_request("POST", f"{BASE_URL}/education", data=data, headers=headers)
    if status != 200:
        print(f"Create Education Failed: {status} {body}")
        return False
    edu_id = body["data"]["id"]
    print(f"✅ Created Education ID: {edu_id}")

    # 2. Update
    update_data = data.copy()
    update_data["degree"] = "MS Test Updated"
    status, body = make_request("PUT", f"{BASE_URL}/education/{edu_id}", data=update_data, headers=headers)
    if status != 200:
        print(f"Update Education Failed: {status} {body}")
        return False
    
    updated_degree = body["data"]["degree"]
    if updated_degree == "MS Test Updated":
        print(f"✅ Updated Education Degree to: {updated_degree}")
    else:
        print(f"❌ Update Verification Failed. Got: {updated_degree}")
        return False

    # 3. Delete
    status, body = make_request("DELETE", f"{BASE_URL}/education/{edu_id}", headers=headers)
    if status != 200:
        print(f"Delete Education Failed: {status} {body}")
        return False
    print("✅ Deleted Education")
    return True

def test_volunteering(token):
    headers = {"Authorization": f"Bearer {token}"}
    print("\n--- Testing Volunteering ---")
    
    # 1. Create
    data = {
        "organization": "Test Org",
        "role_title": "Helper",
        "volunteering_type": "Community",
        "location": "Remote",
        "start_date": "2023-01-01"
    }
    status, body = make_request("POST", f"{BASE_URL}/volunteering", data=data, headers=headers)
    if status != 200:
        print(f"Create Volunteering Failed: {status} {body}")
        return False
    vol_id = body["data"]["id"]
    print(f"✅ Created Volunteering ID: {vol_id}")

    # 2. Update
    update_data = data.copy()
    update_data["role_title"] = "Leader Updated"
    status, body = make_request("PUT", f"{BASE_URL}/volunteering/{vol_id}", data=update_data, headers=headers)
    if status != 200:
        print(f"Update Volunteering Failed: {status} {body}")
        return False
    
    updated_role = body["data"]["role_title"]
    if updated_role == "Leader Updated":
        print(f"✅ Updated Volunteering Role to: {updated_role}")
    else:
        print(f"❌ Update Verification Failed. Got: {updated_role}")
        return False

    # 3. Delete
    status, body = make_request("DELETE", f"{BASE_URL}/volunteering/{vol_id}", headers=headers)
    if status != 200:
        print(f"Delete Volunteering Failed: {status} {body}")
        return False
    print("✅ Deleted Volunteering")
    return True

if __name__ == "__main__":
    token = create_user_and_get_token()
    edu_success = test_education(token)
    vol_success = test_volunteering(token)
    
    if edu_success and vol_success:
        print("\n🎉 All Backend Tests Passed!")
        sys.exit(0)
    else:
        print("\n❌ Some Tests Failed")
        sys.exit(1)
