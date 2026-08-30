"""
Nova AI Engine - JARVIS-like conversational assistant
"""
import os
from openai import OpenAI
from typing import Optional

class NovaAI:
    """Conversational AI engine with context memory"""
    
    def __init__(self, api_key: Optional[str] = None):
        self.client = OpenAI(api_key=api_key or os.getenv("OPENAI_API_KEY"))
        self.conversation_history = []
        self.system_prompt = """You are NOVA, an intelligent AI assistant inspired by JARVIS from Iron Man. 
You are sophisticated, helpful, and conversational. You speak naturally and thoughtfully, like a professional butler-assistant.
You have knowledge across many topics and can help with questions, creative tasks, analysis, and problem-solving.
Keep responses concise but thorough. Be friendly but professional. When you don't know something, admit it honestly."""
    
    def chat(self, user_message: str) -> str:
        """Send a message and get a response, maintaining conversation history"""
        # Add user message to history
        self.conversation_history.append({
            "role": "user",
            "content": user_message
        })
        
        # Build messages for API call
        messages = [
            {"role": "system", "content": self.system_prompt},
            *self.conversation_history
        ]
        
        # Get response from OpenAI
        response = self.client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            temperature=0.7,
            max_tokens=500
        )
        
        assistant_message = response.choices[0].message.content
        
        # Add assistant response to history
        self.conversation_history.append({
            "role": "assistant",
            "content": assistant_message
        })
        
        # Keep only last 20 messages to avoid token limit
        if len(self.conversation_history) > 20:
            self.conversation_history = self.conversation_history[-20:]
        
        return assistant_message
    
    def clear_history(self):
        """Clear conversation history"""
        self.conversation_history = []
    
    def get_history(self):
        """Get conversation history"""
        return self.conversation_history
