# anti_bot.py
import time
import hashlib
import random
import string
from PIL import Image, ImageDraw, ImageFont
import io
import base64
import math

class AdvancedAntiBot:
    def __init__(self):
        self.challenges = {}
    
    def generate_challenge(self, session_id: str) -> dict:
        """Génère un défi anti-bot complexe"""
        
        challenge_type = random.choice([
            "visual_puzzle",
            "math_logic",
            "pattern_recognition",
            "memory_game"
        ])
        
        if challenge_type == "visual_puzzle":
            return self._visual_puzzle_challenge(session_id)
        elif challenge_type == "math_logic":
            return self._math_logic_challenge(session_id)
        elif challenge_type == "pattern_recognition":
            return self._pattern_challenge(session_id)
        else:
            return self._memory_challenge(session_id)
    
    def _visual_puzzle_challenge(self, session_id: str) -> dict:
        """Puzzle visuel avec distorsions"""
        # Création d'une image avec texte déformé
        width, height = 300, 100
        image = Image.new('RGB', (width, height), color='white')
        draw = ImageDraw.Draw(image)
        
        # Génération de texte aléatoire
        text = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
        
        # Application de distorsions
        for i, char in enumerate(text):
            # Position aléatoire avec légère distorsion
            x = 40 + i * 35 + random.randint(-5, 5)
            y = 30 + random.randint(-10, 10)
            
            # Rotation aléatoire
            char_image = Image.new('RGBA', (30, 30), (255, 255, 255, 0))
            char_draw = ImageDraw.Draw(char_image)
            
            # Dessiner le caractère avec distorsion
            char_draw.text((5, 5), char, fill='black')
            
            # Appliquer une rotation
            rotated = char_image.rotate(random.randint(-15, 15), expand=1)
            
            # Coller sur l'image principale
            image.paste(rotated, (x, y), rotated)
        
        # Ajouter du bruit
        for _ in range(1000):
            x = random.randint(0, width-1)
            y = random.randint(0, height-1)
            draw.point((x, y), fill=(
                random.randint(200, 255),
                random.randint(200, 255),
                random.randint(200, 255)
            ))
        
        # Sauvegarder en mémoire
        img_byte_arr = io.BytesIO()
        image.save(img_byte_arr, format='PNG')
        img_byte_arr = img_byte_arr.getvalue()
        
        # Stocker la réponse
        self.challenges[session_id] = {
            "answer": text,
            "expires": time.time() + 120  # 2 minutes
        }
        
        return {
            "type": "visual_puzzle",
            "image": base64.b64encode(img_byte_arr).decode(),
            "instruction": "Entrez les 6 caractères que vous voyez dans l'image (majuscules et chiffres)",
            "difficulty": "medium"
        }
    
    def _math_logic_challenge(self, session_id: str) -> dict:
        """Problème mathématique/logique complexe"""
        problems = [
            {
                "question": "Si 2x + 3y = 12 et x - y = 1, quelle est la valeur de x?",
                "answer": "3",
                "type": "algebra"
            },
            {
                "question": "Quel est le prochain nombre: 2, 3, 5, 9, 17, ?",
                "answer": "33",
                "type": "sequence"
            },
            {
                "question": "Un train parcourt 120 km en 1h30. Quelle est sa vitesse moyenne en km/h?",
                "answer": "80",
                "type": "physics"
            }
        ]
        
        problem = random.choice(problems)
        self.challenges[session_id] = {
            "answer": problem["answer"],
            "expires": time.time() + 180
        }
        
        return {
            "type": "math_logic",
            "question": problem["question"],
            "instruction": "Répondez avec un nombre uniquement",
            "difficulty": "hard"
        }
    
    def _pattern_challenge(self, session_id: str) -> dict:
        """Reconnaissance de pattern complexe"""
        patterns = [
            {"sequence": "△ □ ○ △ □", "next": "○", "type": "shapes"},
            {"sequence": "1, 4, 9, 16, 25", "next": "36", "type": "squares"},
            {"sequence": "A, D, G, J", "next": "M", "type": "letters"}
        ]
        
        pattern = random.choice(patterns)
        self.challenges[session_id] = {
            "answer": pattern["next"],
            "expires": time.time() + 150
        }
        
        return {
            "type": "pattern_recognition",
            "sequence": pattern["sequence"],
            "instruction": f"Quel est le prochain élément? Type: {pattern['type']}",
            "difficulty": "medium"
        }
    
    def verify_challenge(self, session_id: str, answer: str) -> bool:
        """Vérifie la réponse au défi"""
        if session_id not in self.challenges:
            return False
        
        challenge = self.challenges[session_id]
        
        if time.time() > challenge["expires"]:
            del self.challenges[session_id]
            return False
        
        # Tolérance pour les réponses numériques
        if answer.strip().isdigit() and challenge["answer"].isdigit():
            correct = int(answer.strip()) == int(challenge["answer"])
        else:
            # Pour les textes, vérification exacte (sans sensibilité à la casse)
            correct = answer.strip().lower() == challenge["answer"].lower()
        
        if correct:
            del self.challenges[session_id]
            return True
        
        # Limiter les tentatives
        if "attempts" not in challenge:
            challenge["attempts"] = 1
        else:
            challenge["attempts"] += 1
        
        if challenge["attempts"] >= 3:
            del self.challenges[session_id]
        
        return False