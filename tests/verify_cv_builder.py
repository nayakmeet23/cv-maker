import urllib.request
import urllib.parse
import urllib.error
import json
import time
import sys

BASE_URL = "http://localhost:8000/api/v1"

def make_request(method, url, data=None, headers=None):
    if headers is None:
        headers = {}
    
    if data:
        json_data = json.dumps(data).encode("utf-8")
        headers["Content-Type"] = "application/json"
    else:
        json_data = None

    req = urllib.request.Request(url, data=json_data, headers=headers, method=method)
    
    try:
        with urllib.request.urlopen(req) as response:
            status = response.status
            if method == "POST" and "pdf" in url:
                # For PDF, return raw bytes
                return status, response.read()
            
            response_body = response.read().decode("utf-8")
            if response_body:
                return status, json.loads(response_body)
            return status, {}
    except urllib.error.HTTPError as e:
        error_body = e.read().decode("utf-8")
        print(f"HTTP Error {e.code}: {error_body}")
        try:
            return e.code, json.loads(error_body)
        except:
             return e.code, error_body
    except Exception as e:
        print(f"Request Error: {e}")
        return 500, str(e)

def create_user_and_get_token():
    timestamp = int(time.time())
    email = f"cvbuilder_{timestamp}@example.com"
    password = "password123"
    
    print(f"Creating user {email}...")
    
    # Signup
    status, body = make_request(
        "POST", 
        f"{BASE_URL}/auth/signup", 
        data={
            "email": email, 
            "password": password,
            "full_name": "CV Builder Test User"
        },
        headers={"Content-Type": "application/json"}
    )
    
    if status == 200 and body.get("success"):
        return body["data"]["access_token"]
    
    print(f"Signup failed: {status} {body}")
    sys.exit(1)

def setup_test_data(token):
    headers = {"Authorization": f"Bearer {token}"}
    
    print("Setting up Profile...")
    make_request("PUT", f"{BASE_URL}/profile", 
                 data={
                     "full_name": "John Doe", 
                     "bio": "Software Engineer",
                     "email": "john@example.com",
                     "phone": "+1234567890",
                     "location": "New York, USA"
                 }, 
                 headers=headers)
    
    print("Adding Experience...")
    make_request("POST", f"{BASE_URL}/experience", 
                 data={
                     "organization": "Tech Corp", 
                     "job_title": "Senior Dev", 
                     "employment_type": "Full-time",
                     "location": "San Francisco, CA",
                     "start_date": "2020-01-01",
                     "current": True,
                     "description_bullets": ["Led team", "Built API"],
                     "summary": "Worked on core platform"
                 }, 
                 headers=headers)
                 
    print("Adding Education...")
    make_request("POST", f"{BASE_URL}/education", 
                 data={
                     "institution": "University of Code", 
                     "degree": "BSc", 
                     "field_of_study": "CS",
                     "location": "Boston, MA",
                     "start_year": 2016,
                     "end_year": 2020
                 }, 
                 headers=headers)

def test_cv_builder_api(token):
    headers = {"Authorization": f"Bearer {token}"}
    
    print("\n--- Testing GET /cv-builder/data ---")
    status, body = make_request("GET", f"{BASE_URL}/cv-builder/data", headers=headers)
    
    if status == 200 and body.get("success"):
        data = body["data"]
        print("✅ Fetched CV Data successfully")
        
        # Verify specific fields
        if data["profile"]["full_name"] == "John Doe":
            print("✅ Profile data correct")
        else:
            print(f"❌ Profile data mismatch: {data['profile']}")
            
        if len(data["experience"]) > 0:
            print("✅ Experience data present")
        else:
             print("❌ Experience data missing")
             
        if len(data["education"]) > 0:
            print("✅ Education data present")
        else:
             print("❌ Education data missing")
        
        return data
    else:
        print(f"❌ Failed to fetch CV data: {status} {body}")
        sys.exit(1)

def test_pdf_generation(token, cv_data):
    headers = {"Authorization": f"Bearer {token}"}
    
    print("\n--- Testing POST /cv-builder/generate-pdf ---")
    
    # Construct payload similar to frontend
    payload = {
        "profile": cv_data["profile"],
        "sections": ["experience", "education"],
        "experience": cv_data["experience"],
        "education": cv_data["education"]
    }
    
    status, raw_response = make_request("POST", f"{BASE_URL}/cv-builder/generate-pdf", data=payload, headers=headers)
    
    if status == 200:
        # Check if response looks like PDF (starts with %PDF)
        if raw_response.startswith(b"%PDF"):
            print("✅ PDF generated successfully (Header verified)")
            print(f"📦 PDF Size: {len(raw_response)} bytes")
        else:
            print("❌ Response verification failed: Not a PDF")
            print(f"First 100 bytes: {raw_response[:100]}")
    else:
        print(f"❌ PDF Generation failed: {status}")
        # print response body if possible
        try:
             print(json.loads(raw_response))
        except:
             pass

if __name__ == "__main__":
    token = create_user_and_get_token()
    setup_test_data(token)
    cv_data = test_cv_builder_api(token)
    test_pdf_generation(token, cv_data)
    print("\n🎉 CV Builder Verification Complete!")
