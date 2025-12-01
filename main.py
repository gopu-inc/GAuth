# main.py
from fastapi import FastAPI, Request, Response, HTTPException, Depends
from fastapi.responses import RedirectResponse, JSONResponse
from pydantic import BaseModel, EmailStr
import uvicorn

app = FastAPI(title="G.Auth 2.0", version="2.0.0")

# Initialisation des services
gauth = GAuthToken(secret_key="VOTRE_CLE_SECRETE_TRES_COMPLEXE")
anti_bot = AdvancedAntiBot()
email_service = GmailService(
    email="votre.email@gmail.com",
    password="votre_mot_de_passe_app"  # Utiliser un mot de passe d'application Gmail
)
flow_manager = AuthFlowManager(gauth, anti_bot, email_service)

# Modèles Pydantic
class RegisterRequest(BaseModel):
    email: EmailStr
    password: str
    username: str
    device_fingerprint: str  # Hash du device

class ChallengeResponse(BaseModel):
    session_id: str
    challenge_answer: str
    verification_code: str

# Routes
@app.post("/api/v2/auth/register/start")
async def start_registration(request: RegisterRequest):
    """Démarre le processus d'inscription avec vérification anti-bot"""
    result = flow_manager.start_registration(
        email=request.email,
        password=request.password,
        user_data={
            "username": request.username,
            "device_fingerprint": request.device_fingerprint
        }
    )
    
    if not result["success"]:
        raise HTTPException(status_code=400, detail=result["error"])
    ´
    return result

@app.post("/api/v2/auth/register/complete")
async def complete_registration(response: ChallengeResponse):
    """Complete l'inscription et redirige automatiquement"""
    result = flow_manager.complete_registration(
        session_id=response.session_id,
        challenge_answer=response.challenge_answer,
        verification_code=response.verification_code,
        device_fingerprint="device_hash_from_request"
    )
    
    if not result["success"]:
        raise HTTPException(status_code=400, detail=result["error"])
    
    # Redirection automatique vers le dashboard
    if result.get("redirect"):
        return RedirectResponse(
            url=result["redirect_url"],
            status_code=302,
            headers={
                "X-GAuth-Token": result["tokens"]["token"],
                "X-GAuth-New-User": "true"
            }
        )
    
    return result

@app.get("/auth/callback")
async def auth_callback(
    token: str,
    auto_login: bool = False,
    source: str = None
):
    """Callback pour la connexion automatique"""
    # Vérifier le token et créer la session
    # Rediriger vers le dashboard
    
    return RedirectResponse(
        url="https://app.gauth.com/dashboard",
        status_code=302,
        headers={
            "Set-Cookie": f"gauth_token={token}; HttpOnly; Secure; SameSite=Strict; Path=/"
        }
    )

# Middleware de sécurité
@app.middleware("http")
async def security_middleware(request: Request, call_next):
    # Ajouter des headers de sécurité
    response = await call_next(request)
    
    # Headers de sécurité modernes
    security_headers = {
        "X-Frame-Options": "DENY",
        "X-Content-Type-Options": "nosniff",
        "X-XSS-Protection": "1; mode=block",
        "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
        "Content-Security-Policy": "default-src 'self'",
        "Referrer-Policy": "strict-origin-when-cross-origin",
        "Permissions-Policy": "geolocation=(), microphone=(), camera=()"
    }
    
    for header, value in security_headers.items():
        response.headers[header] = value
    
    return response

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        ssl_keyfile="key.pem",
        ssl_certfile="cert.pem"
    )