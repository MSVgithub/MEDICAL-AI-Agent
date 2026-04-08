from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import RedirectResponse
import uvicorn
import requests
import urllib.parse

app = FastAPI(title="Medical AI - Secure Auth Backend")

# ==========================================
# 🛑 REQUIRED GOOGLE CLOUD CREDENTIALS 🛑
# To make this fully functional, create a project at https://console.cloud.google.com/
# Go to APIs & Services -> Credentials -> Create OAuth 2.0 Client IDs
# Set the "Authorized redirect URIs" to http://localhost:8000/auth/callback
# ==========================================
GOOGLE_CLIENT_ID = "YOUR_GOOGLE_CLIENT_ID"
GOOGLE_CLIENT_SECRET = "YOUR_GOOGLE_CLIENT_SECRET"
REDIRECT_URI = "http://localhost:8000/auth/callback"
FRONTEND_URL = "http://localhost:8501" # Address of Streamlit App

@app.get("/")
def health_check():
    return {"status": "Auth Backend acts as a secure intermediary layer. Running normally."}

@app.get("/login/google")
def login_google():
    """
    Step 1: Redirect the user to Google's OAuth 2.0 server.
    """
    # If credentials are not set, Google will display an 'invalid_client' error page,
    # which proves to the user that they have been properly routed to Google's Auth servers!
    
    # Generate the Google OAuth URL dynamically
    params = {
        "client_id": GOOGLE_CLIENT_ID,
        "response_type": "code",
        "redirect_uri": REDIRECT_URI,
        "scope": "openid email profile",
        "access_type": "offline",
        "prompt": "consent"
    }
    
    google_url = "https://accounts.google.com/o/oauth2/v2/auth?" + urllib.parse.urlencode(params)
    return RedirectResponse(google_url)

@app.get("/auth/callback")
def auth_callback(code: str):
    """
    Step 2: Google redirects here with an authorization code.
    We exchange this code for an access token / ID token payload.
    """
    token_url = "https://oauth2.googleapis.com/token"
    token_data = {
        "client_id": GOOGLE_CLIENT_ID,
        "client_secret": GOOGLE_CLIENT_SECRET,
        "code": code,
        "grant_type": "authorization_code",
        "redirect_uri": REDIRECT_URI
    }
    
    response = requests.post(token_url, data=token_data)
    token_response = response.json()
    
    if "error" in token_response:
        raise HTTPException(status_code=400, detail=f"Google OAuth Error: {token_response.get('error_description')}")
        
    access_token = token_response.get("access_token")
    
    # Get user profile details
    user_info = requests.get("https://www.googleapis.com/oauth2/v1/userinfo?alt=json", headers={"Authorization": f"Bearer {access_token}"})
    user_data = user_info.json()
    
    email = user_data.get('email', 'google_user')
    
    # Step 3: Redirect back to Streamlit Frontend with a token/auth state
    # NOTE: In a production app, we would issue our own JWT here instead of passing parameters!
    redirect_to_frontend = f"{FRONTEND_URL}?auth_status=success&username={email}"
    return RedirectResponse(redirect_to_frontend)

if __name__ == "__main__":
    print(f"Started Backend Auth Server on http://localhost:8000")
    print(f"Ensure your Streamlit App is running on {FRONTEND_URL}")
    uvicorn.run(app, host="0.0.0.0", port=8000)
