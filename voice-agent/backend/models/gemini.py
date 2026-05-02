import google.generativeai as genai
import logging
from typing import List, Dict, Optional
from .. import config

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class GeminiClient:
    def __init__(self):
        try:
            genai.configure(api_key=config.GOOGLE_API_KEY)
            self.model = genai.GenerativeModel('gemini-1.5-flash')
            logger.info("GeminiClient initialized with gemini-1.5-flash")
        except Exception as e:
            logger.error(f"Failed to initialize GeminiClient: {str(e)}")
            self.model = None

    def detect_intent(self, user_text: str) -> str:
        """
        Classifies the user's message into one of 5 intents.
        """
        if not self.model:
            return "general_chat"

        system_prompt = (
            "You are an intent classifier for a voice assistant. "
            "Classify the user's message into EXACTLY one of these intents: "
            "web_search, doc_qa, send_email, book_meeting, general_chat\n\n"
            "Rules:\n"
            "- web_search: user wants to find or look up information online\n"
            "- doc_qa: user asks about their documents or uploaded files\n"
            "- send_email: user wants to send an email to someone\n"
            "- book_meeting: user wants to schedule or book a meeting/event\n"
            "- general_chat: anything else, greetings, questions, conversation\n\n"
            "Examples:\n"
            "'Search latest AI news' -> web_search\n"
            "'What does my document say about pricing' -> doc_qa\n"
            "'Email John about the project update' -> send_email\n"
            "'Book a meeting with Sarah tomorrow 3pm' -> book_meeting\n"
            "'Hey how are you' -> general_chat\n\n"
            "Respond with ONLY the intent label. Nothing else."
        )

        try:
            prompt = f"{system_prompt}\n\nUser text: {user_text}"
            response = self.model.generate_content(prompt)
            intent = response.text.strip().lower()
            
            valid_intents = {"web_search", "doc_qa", "send_email", "book_meeting", "general_chat"}
            if intent in valid_intents:
                return intent
            
            # Check if it contains one of the valid intents
            for valid in valid_intents:
                if valid in intent:
                    return valid
            
            logger.warning(f"Unexpected intent response: {intent}")
            return "general_chat"
        except Exception as e:
            logger.error(f"Intent detection failed: {str(e)}")
            return "general_chat"

    def generate_response(self, user_text: str, tool_result: str, chat_history: List[Dict]) -> str:
        """
        Generates a natural language response based on a tool's output.
        """
        if not self.model:
            return "I'm sorry, I'm having trouble connecting to my brain right now."

        system_prompt = (
            "You are a helpful, concise voice assistant. "
            f"You have already used a tool and got this result: {tool_result}\n"
            "Use this result to answer the user naturally. "
            "Keep responses under 3 sentences — this will be spoken aloud. "
            "Do not use bullet points, markdown, or special characters."
        )

        try:
            # Prepare messages: chat_history + current prompt
            messages = []
            for msg in chat_history:
                role = "user" if msg["role"] == "user" else "model"
                messages.append({"role": role, "parts": [msg["content"]]})
            
            payload = f"{system_prompt}\n\nUser says: {user_text}"
            messages.append({"role": "user", "parts": [payload]})
            
            response = self.model.generate_content(messages)
            return response.text.strip()
        except Exception as e:
            logger.error(f"Response generation failed: {str(e)}")
            return "I found some information but I'm having trouble summarizing it for you."

    def chat(self, user_text: str, chat_history: List[Dict]) -> str:
        """
        Handles general conversation.
        """
        if not self.model:
            return "Hello! I'm here, but I'm currently unable to process your request."

        system_prompt = (
            "You are a friendly, concise voice assistant. "
            "Keep all responses under 3 sentences. "
            "No bullet points or markdown — responses are spoken aloud."
        )

        try:
            messages = []
            # We don't use chat.start_chat because we manage history manually as requested
            for msg in chat_history:
                role = "user" if msg["role"] == "user" else "model"
                messages.append({"role": role, "parts": [msg["content"]]})
            
            payload = f"{system_prompt}\n\nUser says: {user_text}"
            messages.append({"role": "user", "parts": [payload]})
            
            response = self.model.generate_content(messages)
            return response.text.strip()
        except Exception as e:
            logger.error(f"Chat failed: {str(e)}")
            return "I'm sorry, I'm having a bit of trouble talking right now. How else can I help?"

if __name__ == "__main__":
    # Simple test suite
    client = GeminiClient()
    
    print("--- Testing Intent Detection ---")
    tests = [
        "What's the weather in Tokyo?",
        "Read my pdf about marketing",
        "Send an email to boss",
        "Schedule a call for Friday",
        "Hi there, how is your day?"
    ]
    for t in tests:
        print(f"Text: '{t}' -> Intent: {client.detect_intent(t)}")
    
    print("\n--- Testing General Chat ---")
    history = [{"role": "user", "content": "My name is Alice."}]
    print(f"Response: {client.chat('What is my name?', history)}")
