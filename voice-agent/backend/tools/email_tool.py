import os
import base64
import json
import logging
from email.mime.text import MIMEText
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from ..models.gemini import GeminiClient
from .. import config

logger = logging.getLogger(__name__)

# If modifying these scopes, delete the file backend/data/gmail_token.json.
SCOPES = ['https://www.googleapis.com/auth/gmail.send']

class GmailTool:
    def __init__(self, token_path: str = "voice-agent/backend/data/gmail_token.json"):
        self.token_path = token_path
        self.gemini = GeminiClient()
        self.creds = None

    def authenticate(self) -> bool:
        """
        Authenticates with Gmail API.
        """
        try:
            if os.path.exists(self.token_path):
                self.creds = Credentials.from_authorized_user_file(self.token_path, SCOPES)
            
            if not self.creds or not self.creds.valid:
                if self.creds and self.creds.expired and self.creds.refresh_token:
                    self.creds.refresh(Request())
                else:
                    client_config = {
                        "installed": {
                            "client_id": config.GMAIL_CLIENT_ID,
                            "client_secret": config.GMAIL_CLIENT_SECRET,
                            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                            "token_uri": "https://oauth2.googleapis.com/token",
                        }
                    }
                    flow = InstalledAppFlow.from_client_config(client_config, SCOPES)
                    self.creds = flow.run_local_server(port=0)
                
                with open(self.token_path, 'w') as token:
                    token.write(self.creds.to_json())
            
            return True
        except Exception as e:
            logger.error(f"Gmail authentication failed: {str(e)}")
            return False

    def send_email(self, to: str, subject: str, body: str) -> str:
        """
        Sends an email via Gmail API.
        """
        if not self.authenticate():
            return "Failed to authenticate with Gmail. Please check your credentials."

        try:
            service = build('gmail', 'v1', credentials=self.creds)
            message = MIMEText(body)
            message['to'] = to
            message['from'] = 'me'
            message['subject'] = subject
            raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
            
            service.users().messages().send(userId='me', body={'raw': raw}).execute()
            return f"Email sent to {to} successfully"
        except Exception as e:
            logger.error(f"Failed to send email: {str(e)}")
            return f"Failed to send email: {str(e)}"

    def parse_email_intent(self, user_text: str) -> dict:
        """
        Extracts email details from user text using Gemini.
        """
        prompt = (
            "Extract email details from this voice command.\n"
            "Return ONLY a JSON object with keys: to, subject, body.\n"
            "If any field is unclear, use an empty string.\n"
            f"Voice command: {user_text}"
        )
        
        try:
            response = self.gemini.chat(prompt, [])
            # Basic JSON extraction from text
            start = response.find("{")
            end = response.rfind("}") + 1
            if start != -1 and end != -1:
                return json.loads(response[start:end])
            return {"to": "", "subject": "", "body": ""}
        except Exception as e:
            logger.error(f"Error parsing email intent: {str(e)}")
            return {"to": "", "subject": "", "body": ""}

if __name__ == "__main__":
    # Test case
    tool = GmailTool()
    print(tool.parse_email_intent("Email Sarah about the project deadline"))
