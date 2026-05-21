import os
import shutil
import uuid
from pathlib import Path
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from app.services.voice_service import speech_to_text, text_to_speech
from app.services.session_service import add_message, get_history
from app.services.sarvam_service import generate_response

router = APIRouter(
    tags=["Voice Interface"]
)

def detect_lang_code(text: str) -> str:
    """
    Detects language code based on unicode character ranges.
    - Devanagari (Hindi) range: \u0900 to \u097f
    - Kannada range: \u0c80 to \u0cff
    - Default to English (en-IN)
    """
    if any('\u0900' <= char <= '\u097f' for char in text):
        return "hi-IN"
    elif any('\u0c80' <= char <= '\u0cff' for char in text):
        return "kn-IN"
    return "en-IN"


@router.post("/voice-chat")
async def voice_chat(
    file: UploadFile = File(...),
    session_id: str = Form("test_session")
):
    """
    Voice Chat endpoint.
    1. Receives an uploaded audio file (WAV/MP3/WebM).
    2. Saves it temporarily.
    3. Calls Speech-to-Text to transcribe it.
    4. Feeds the transcription to the existing conversational chatbot pipeline.
    5. Synthesizes the text reply to speech.
    6. Returns the transcription, chatbot response, and output audio URL.
    """
    # Create a temporary directory for incoming audio files if it doesn't exist
    temp_dir = Path(__file__).resolve().parent.parent.parent / "temp_audio"
    temp_dir.mkdir(exist_ok=True)
    
    # Generate unique temporary file name to prevent collisions
    temp_file_name = f"{uuid.uuid4()}_{file.filename}"
    temp_file_path = temp_dir / temp_file_name

    try:
        # Save the uploaded file to disk
        with open(temp_file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # 1. Transcribe the audio file
        recognized_text = speech_to_text(str(temp_file_path))
        
        if not recognized_text:
            raise HTTPException(status_code=400, detail="Could not recognize any speech from the audio.")

        # Check if the transcription returned an error message
        if recognized_text.startswith("[Error]"):
            raise HTTPException(status_code=500, detail=recognized_text)

        # 2. Feed text query into existing chatbot & memory pipeline
        add_message(session_id, "user", recognized_text)
        conversation_history = get_history(session_id)
        
        # Call the existing Sarvam service (RAG + Counselor + Intent)
        ai_reply = generate_response(conversation_history)
        
        # Save the assistant response
        add_message(session_id, "assistant", ai_reply)

        # 3. Detect language of the reply and convert to speech
        lang_code = detect_lang_code(recognized_text)
        audio_filename = text_to_speech(ai_reply, lang_code)
        
        # Construct the static URL path for audio playback
        audio_url = f"http://127.0.0.1:8000/static/{audio_filename}"

        return {
            "recognized_text": recognized_text,
            "response": ai_reply,
            "audio_url": audio_url
        }

    except Exception as e:
        print(f"Error in voice-chat route: {e}")
        # Clean up in case of failure
        if temp_file_path.exists():
            os.remove(temp_file_path)
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        # Clean up temporary input file after transcription completes
        if temp_file_path.exists():
            os.remove(temp_file_path)
            print(f"Cleaned up temp audio file: {temp_file_name}")
