"""
Quick test to verify JWT token generation and validation
"""
import sys
sys.path.insert(0, '/app')

from app.core.auth import create_access_token, verify_token
from app.core.config import SECRET_KEY

# Create a token
test_token = create_access_token(data={"sub": 999, "email": "test@test.com"})
print(f"Generated token: {test_token[:50]}...")

# Try to verify it
try:
    payload = verify_token(test_token)
    print(f"✅ Token verified successfully!")
    print(f"Payload: {payload}")
except Exception as e:
    print(f"❌ Token verification failed: {e}")

print(f"SECRET_KEY (first 20 chars): {SECRET_KEY[:20]}")
