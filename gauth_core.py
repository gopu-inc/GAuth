# gauth_core.py
import secrets
import hashlib
import json
import base64
from datetime import datetime, timedelta
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ed25519
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import argon2

class GAuthToken:
    def __init__(self, secret_key: str):
        self.secret_key = secret_key
        self.fernet = Fernet(self._derive_key(secret_key))
        self.private_key = ed25519.Ed25519PrivateKey.generate()
        self.public_key = self.private_key.public_key()
    
    def _derive_key(self, password: str) -> bytes:
        """Dérivation de clé avec Argon2"""
        salt = b'gauth_salt_secure_2024'
        kdf = argon2.PasswordHasher(
            time_cost=3,  # Augmenter en production
            memory_cost=65536,
            parallelism=4,
            hash_len=32,
            salt_len=16
        )
        return base64.urlsafe_b64encode(
            hashlib.sha256(
                kdf.hash(password + salt).encode()
            ).digest()
        )
    
    def generate_token(self, user_data: dict, device_fingerprint: str) -> dict:
        """Génération d'un token G.Auth sécurisé"""
        
        # Header avec metadata avancée
        header = {
            "alg": "ED25519",
            "typ": "GAUTH",
            "ver": "2.0",
            "enc": "AES-256-GCM",
            "kid": base64.b64encode(self.public_key.public_bytes_raw()).decode()[:16]
        }
        
        # Payload chiffré
        payload = {
            "sub": user_data["id"],
            "email": user_data["email"],
            "exp": (datetime.utcnow() + timedelta(minutes=15)).isoformat(),
            "iat": datetime.utcnow().isoformat(),
            "jti": secrets.token_urlsafe(32),
            "session_id": secrets.token_urlsafe(24),
            "device_hash": hashlib.sha3_512(device_fingerprint.encode()).hexdigest(),
            "risk_level": self._calculate_risk_level(user_data),
            "permissions": user_data.get("permissions", ["user:basic"]),
            "auth_level": "mfa_completed" if user_data.get("mfa_verified") else "password_only"
        }
        
        # Chiffrement du payload
        encrypted_payload = self.fernet.encrypt(
            json.dumps(payload).encode()
        )
        
        # Signature
        message = f"{json.dumps(header)}.{base64.urlsafe_b64encode(encrypted_payload).decode()}"
        signature = self.private_key.sign(message.encode())
        
        return {
            "token": f"{base64.urlsafe_b64encode(json.dumps(header).encode()).decode()}"
                     f".{base64.urlsafe_b64encode(encrypted_payload).decode()}"
                     f".{base64.urlsafe_b64encode(signature).decode()}",
            "refresh_token": self._generate_refresh_token(user_data["id"]),
            "expires_in": 900,  # 15 minutes
            "token_type": "GAuth"
        }
    
    def _generate_refresh_token(self, user_id: str) -> str:
        """Génération d'un refresh token sécurisé"""
        token_data = {
            "type": "refresh",
            "user_id": user_id,
            "exp": (datetime.utcnow() + timedelta(days=7)).isoformat(),
            "jti": secrets.token_urlsafe(32),
            "chain_hash": hashlib.sha3_512(
                f"{user_id}{secrets.token_urlsafe(16)}".encode()
            ).hexdigest()
        }
        return self.fernet.encrypt(
            json.dumps(token_data).encode()
        ).decode()
    
    def _calculate_risk_level(self, user_data: dict) -> int:
        """Calcul du niveau de risque (0-100)"""
        risk = 0
        if not user_data.get("email_verified"):
            risk += 30
        if user_data.get("new_device", True):
            risk += 40
        if user_data.get("suspicious_location", False):
            risk += 30
        return min(risk, 100)