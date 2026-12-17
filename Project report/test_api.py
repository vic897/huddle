import jwt
import datetime
import requests

secret = "huddle-super-secret-development-jwt-token-key-256bit-min"
now = datetime.datetime.now(datetime.timezone.utc)
payload = {
    "sub": "dacdcde1-f537-4dc2-9f21-2ea54880b9ce",
    "email": "vinaykumar_1ce24cs183@cityengineeringcollege.ac.in",
    "roles": ["ROLE_USER"],
    "iat": int(now.timestamp()),
    "exp": int((now + datetime.timedelta(days=7)).timestamp())
}

token = jwt.encode(payload, secret.encode("utf-8"), algorithm="HS256")
print("Generated Token:", token)

headers = {"Authorization": f"Bearer {token}"}
res = requests.get("http://localhost:8080/api/users/me", headers=headers)
print("GET /api/users/me status:", res.status_code)
if res.ok:
    print("User profile:", res.json())
else:
    print("Response text:", res.text)
