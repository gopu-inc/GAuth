# email_service.py
import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.image import MIMEImage
import os
from datetime import datetime
import jinja2

class GmailService:
    def __init__(self, email: str, password: str):
        self.email = email
        self.password = password
        self.smtp_server = "smtp.gmail.com"
        self.port = 587
        
        # Configuration du template engine
        self.template_loader = jinja2.FileSystemLoader(searchpath="./templates")
        self.template_env = jinja2.Environment(loader=self.template_loader)
    
    def send_welcome_email(self, to_email: str, username: str, login_link: str) -> bool:
        """Envoie un email de bienvenue avec lien de connexion automatique"""
        
        # Charger le template HTML
        template = self.template_env.get_template("welcome_email.html")
        
        # Rendre le template avec les données
        html_content = template.render(
            username=username,
            login_link=login_link,
            current_year=datetime.now().year,
            support_email="support@gauth.com"
        )
        
        # Créer le message
        message = MIMEMultipart("alternative")
        message["Subject"] = f"🎉 Bienvenue sur G.Auth, {username} !"
        message["From"] = f"G.Auth Security <{self.email}>"
        message["To"] = to_email
        
        # Version texte
        text_content = f"""
        Bienvenue sur G.Auth, {username} !
        
        Votre compte a été créé avec succès. Vous êtes maintenant connecté.
        
        Si vous n'êtes pas à l'origine de cette création de compte, 
        contactez immédiatement notre support à security@gauth.com.
        
        © {datetime.now().year} G.Auth Security Systems
        """
        
        # Attacher les deux versions
        message.attach(MIMEText(text_content, "plain"))
        message.attach(MIMEText(html_content, "html"))
        
        # Ajouter le logo en pièce jointe (pour l'embed dans HTML)
        with open("logo.png", "rb") as img_file:
            logo = MIMEImage(img_file.read())
            logo.add_header('Content-ID', '<logo>')
            message.attach(logo)
        
        try:
            # Connexion sécurisée
            context = ssl.create_default_context()
            with smtplib.SMTP(self.smtp_server, self.port) as server:
                server.starttls(context=context)
                server.login(self.email, self.password)
                server.send_message(message)
            
            print(f"Email de bienvenue envoyé à {to_email}")
            return True
            
        except Exception as e:
            print(f"Erreur envoi email: {e}")
            return False
    
    def send_verification_email(self, to_email: str, verification_code: str) -> bool:
        """Envoie un email de vérification"""
        template = self.template_env.get_template("verification_email.html")
        
        html_content = template.render(
            verification_code=verification_code,
            expires_in="10 minutes"
        )
        
        message = MIMEMultipart("alternative")
        message["Subject"] = "🔐 Code de vérification G.Auth"
        message["From"] = f"G.Auth Security <{self.email}>"
        message["To"] = to_email
        
        message.attach(MIMEText(html_content, "html"))
        
        try:
            context = ssl.create_default_context()
            with smtplib.SMTP(self.smtp_server, self.port) as server:
                server.starttls(context=context)
                server.login(self.email, self.password)
                server.send_message(message)
            
            return True
        except Exception as e:
            print(f"Erreur: {e}")
            return False