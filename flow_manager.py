# flow_manager.py
from typing import Dict, Optional
import secrets
import time
import hashlib
from urllib.parse import urlencode

class AuthFlowManager:
    def __init__(self, gauth_core, anti_bot, email_service):
        self.gauth = gauth_core
        self.anti_bot = anti_bot
        self.email_service = email_service
        self.pending_registrations = {}
        self.active_sessions = {}
    
    def start_registration(self, email: str, password: str, user_data: dict) -> Dict:
        """Démarre le processus d'inscription"""
        
        # 1. Vérification des exigences de mot de passe
        if not self._validate_password(password):
            return {
                "success": False,
                "error": "Password does not meet security requirements"
            }
        
        # 2. Générer un ID de session temporaire
        session_id = secrets.token_urlsafe(32)
        
        # 3. Créer le challenge anti-bot
        challenge = self.anti_bot.generate_challenge(session_id)
        
        # 4. Stocker les données en attente
        self.pending_registrations[session_id] = {
            "email": email,
            "password_hash": hashlib.sha3_512(password.encode()).hexdigest(),
            "user_data": user_data,
            "created_at": time.time(),
            "challenge_solved": False,
            "email_verified": False,
            "verification_code": None
        }
        
        # 5. Envoyer le code de vérification par email
        verification_code = str(secrets.randbelow(900000) + 100000)
        self.pending_registrations[session_id]["verification_code"] = verification_code
        
        self.email_service.send_verification_email(email, verification_code)
        
        return {
            "success": True,
            "session_id": session_id,
            "challenge": challenge,
            "next_step": "solve_challenge_and_verify_email",
            "message": "Check your email for verification code"
        }
    
    def complete_registration(self, session_id: str, challenge_answer: str, 
                            verification_code: str, device_fingerprint: str) -> Dict:
        """Complete l'inscription et connecte automatiquement"""
        
        if session_id not in self.pending_registrations:
            return {"success": False, "error": "Session expired"}
        
        pending = self.pending_registrations[session_id]
        
        # 1. Vérifier le challenge anti-bot
        if not self.anti_bot.verify_challenge(session_id, challenge_answer):
            return {"success": False, "error": "Anti-bot challenge failed"}
        
        # 2. Vérifier le code email
        if pending["verification_code"] != verification_code:
            return {"success": False, "error": "Invalid verification code"}
        
        # 3. Créer l'utilisateur dans la base de données (simulé)
        user_id = f"user_{secrets.token_urlsafe(16)}"
        user_record = {
            "id": user_id,
            "email": pending["email"],
            "email_verified": True,
            "created_at": datetime.utcnow().isoformat(),
            "mfa_enabled": False,
            "permissions": ["user:basic"],
            "last_login": datetime.utcnow().isoformat(),
            "login_count": 1
        }
        
        # 4. Générer le token G.Auth immédiatement
        tokens = self.gauth.generate_token(user_record, device_fingerprint)
        
        # 5. Créer la session
        self.active_sessions[user_id] = {
            "session_id": tokens["token"].split('.')[2][:16],
            "device_fingerprint": device_fingerprint,
            "created_at": time.time(),
            "last_activity": time.time()
        }
        
        # 6. Préparer la redirection automatique
        redirect_url = self._create_auto_login_url(tokens["token"])
        
        # 7. Envoyer l'email de bienvenue avec lien de connexion
        self.email_service.send_welcome_email(
            pending["email"],
            user_record["email"].split('@')[0],
            redirect_url
        )
        
        # 8. Nettoyer les données temporaires
        del self.pending_registrations[session_id]
        
        return {
            "success": True,
            "user_id": user_id,
            "tokens": tokens,
            "auto_login_url": redirect_url,
            "message": "Registration successful! Redirecting to dashboard...",
            "redirect": True,
            "redirect_url": redirect_url
        }
    
    def _create_auto_login_url(self, token: str) -> str:
        """Crée une URL de redirection avec login automatique"""
        base_url = "https://app.gauth.com/auth/callback"
        params = {
            "token": token,
            "auto_login": "true",
            "source": "registration",
            "timestamp": int(time.time()),
            "signature": hashlib.sha256(
                f"{token}{int(time.time())}".encode()
            ).hexdigest()[:16]
        }
        
        return f"{base_url}?{urlencode(params)}"
    
    def _validate_password(self, password: str) -> bool:
        """Validation stricte du mot de passe"""
        if len(password) < 12:
            return False
        
        checks = [
            any(c.isupper() for c in password),
            any(c.islower() for c in password),
            any(c.isdigit() for c in password),
            any(c in "!@#$%^&*()_+-=[]{}|;:,.<>?" for c in password),
            not any(word in password.lower() for word in ["password", "1234", "qwerty"])
        ]
        
        return all(checks)