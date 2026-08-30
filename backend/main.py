"""
NOVA FastAPI Backend Server
Handles AI conversations, voice processing, and task execution
"""
import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
from ai_engine import NovaAI
import base64
import io

load_dotenv()

app = FastAPI(title="NOVA Assistant API")

# Add CORS middleware to allow frontend requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize AI engine
nova_ai = NovaAI()

# Request/Response models
class MessageRequest(BaseModel):
    message: str

class MessageResponse(BaseModel):
    response: str
    status: str

class AudioRequest(BaseModel):
    audio_base64: str

class HistoryResponse(BaseModel):
    history: list
    status: str

class ClearRequest(BaseModel):
    pass

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "ok", "service": "NOVA Assistant"}

@app.post("/chat", response_model=MessageResponse)
async def chat(request: MessageRequest):
    """Send a message and get a response"""
    try:
        if not request.message.strip():
            raise HTTPException(status_code=400, detail="Message cannot be empty")
        
        response = nova_ai.chat(request.message)
        return MessageResponse(response=response, status="success")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@app.get("/history", response_model=HistoryResponse)
async def get_history():
    """Get conversation history"""
    try:
        history = nova_ai.get_history()
        return HistoryResponse(history=history, status="success")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@app.post("/clear-history")
async def clear_history():
    """Clear conversation history"""
    try:
        nova_ai.clear_history()
        return {"status": "success", "message": "History cleared"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@app.post("/speak")
async def text_to_speech(request: MessageRequest):
    """Convert text to speech (returns audio data URL)"""
    try:
        from openai import OpenAI
        client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        
        if not request.message.strip():
            raise HTTPException(status_code=400, detail="Message cannot be empty")
        
        # Use OpenAI TTS API
        response = client.audio.speech.create(
            model="tts-1",
            voice="nova",
            input=request.message,
            response_format="mp3"
        )
        
        # Convert to base64 for client
        audio_data = response.content
        audio_base64 = base64.b64encode(audio_data).decode("utf-8")
        
        return {
            "status": "success",
            "audio": f"data:audio/mp3;base64,{audio_base64}"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("BACKEND_PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
