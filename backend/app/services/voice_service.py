import os
import wave
import math
import struct
import base64
import requests
import uuid
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
SARVAM_API_KEY = os.getenv("SARVAM_API_KEY")

# -------------------------------------------------------------
# 1. Voice Systems & Audio Processing Basics
# -------------------------------------------------------------
# Speech-to-Text (STT) / Automatic Speech Recognition (ASR):
# Converts spoken acoustic audio waves into written text. This is achieved by sampling 
# the audio at a regular frequency (usually 16kHz) and feeding the digital wave points 
# into a deep learning model (like Sarvam's "saaras:v3") trained on multilingual audio-text pairs.
#
# Text-to-Speech (TTS):
# Converts written text into natural-sounding synthesized speech. Models like Sarvam's 
# "bulbul:v3" map text tokens to phonetic representations and synthesize voice waveforms, 
# returning them as base64-encoded audio bytes.
#
# Multilingual Voice Systems:
# Modern systems support automatic language identification ("language_code": "unknown") or 
# target specific BCP-47 codes (like "hi-IN" for Hindi, "kn-IN" for Kannada, "en-IN" for English).
#
# Fallback Mechanism:
# If the API key is not configured or the network call fails, this service generates a 
# clean tone WAV file using Python's built-in `wave` and `struct` modules. This ensures 
# that the application does not crash and remains testable.

def generate_fallback_wav(file_path: str) -> None:
    """
    Generates a 1-second pure tone (440Hz sine wave) WAV file.
    This acts as a zero-dependency fallback for Text-to-Speech (TTS).
    """
    sample_rate = 16000
    duration = 1.0
    num_samples = int(sample_rate * duration)
    
    with wave.open(file_path, 'w') as wav_file:
        wav_file.setnchannels(1)     # Mono
        wav_file.setsampwidth(2)     # 16-bit
        wav_file.setframerate(sample_rate)
        
        for i in range(num_samples):
            # Generate a 440Hz sine wave tone
            value = int(32767 * math.sin(2 * math.pi * 440 * i / sample_rate))
            # Pack value as a 16-bit signed integer (little-endian)
            data = struct.pack('<h', value)
            wav_file.writeframesraw(data)


def speech_to_text(audio_file_path: str) -> str:
    """
    Transcribes an audio file into text using Sarvam AI's speech-to-text API.
    Supports English, Hindi, Kannada, and automatic language detection.
    
    :param audio_file_path: Path to the local input audio file.
    :return: The transcribed text string.
    """
    # 1. Fallback verification
    if not SARVAM_API_KEY or SARVAM_API_KEY == "your_api_key_here":
        return "[Demo Mode] Please configure your Sarvam API Key to transcribe voice queries."

    endpoint = "https://api.sarvam.ai/speech-to-text"
    headers = {
        "api-subscription-key": SARVAM_API_KEY
    }
    
    # Configure the multipart form fields
    data = {
        "model": "saaras:v3",
        "language_code": "unknown",  # Enable automatic language identification
        "mode": "transcribe"
    }

    try:
        # Open the audio file in binary mode
        with open(audio_file_path, "rb") as f:
            files = {
                "file": (os.path.basename(audio_file_path), f, "audio/wav")
            }
            
            # Send the multipart/form-data request
            response = requests.post(endpoint, headers=headers, data=data, files=files)
            
            if response.status_code == 200:
                response_data = response.json()
                return response_data.get("transcript", "").strip()
            else:
                print(f"Sarvam STT API Error (Status {response.status_code}): {response.text}")
                return f"[Error] Speech-to-Text API returned status code {response.status_code}."
                
    except Exception as e:
        print(f"Sarvam STT Exception: {e}")
        return f"[Error] Speech-to-Text connection failed: {e}"


def text_to_speech(text: str, language_code: str = "en-IN") -> str:
    """
    Synthesizes a text response into a playable audio file.
    Saves the file to the static/ directory and returns the filename.
    
    :param text: The text content to convert to speech.
    :param language_code: The target language code (e.g. 'en-IN', 'hi-IN', 'kn-IN').
    :return: The filename of the generated audio file (saved in backend/static).
    """
    # Ensure the static directory exists
    # Navigate: app/services -> app -> backend -> static
    static_dir = Path(__file__).resolve().parent.parent.parent / "static"
    static_dir.mkdir(exist_ok=True)
    
    output_filename = f"{uuid.uuid4()}.wav"
    output_path = static_dir / output_filename

    # If the API key is unconfigured, generate fallback audio directly
    if not SARVAM_API_KEY or SARVAM_API_KEY == "your_api_key_here":
        generate_fallback_wav(str(output_path))
        return output_filename

    endpoint = "https://api.sarvam.ai/text-to-speech"
    headers = {
        "api-subscription-key": SARVAM_API_KEY,
        "Content-Type": "application/json"
    }
    
    # Map input language hints to valid Sarvam speech BCP-47 codes
    cleaned_lang = language_code.lower()
    target_lang = "en-IN"
    if "hi" in cleaned_lang:
        target_lang = "hi-IN"
    elif "kn" in cleaned_lang or "kannada" in cleaned_lang:
        target_lang = "kn-IN"

    payload = {
        "text": text,
        "target_language_code": target_lang,
        "model": "bulbul:v3",
        "speaker": "shubh"
    }

    try:
        response = requests.post(endpoint, headers=headers, json=payload)
        
        if response.status_code == 200:
            response_data = response.json()
            # Extract base64-encoded audio string from the audios list
            base64_audio = response_data.get("audios", [None])[0]
            
            if base64_audio:
                # Decode the base64 string back into raw binary audio bytes
                audio_bytes = base64.b64decode(base64_audio)
                
                # Write the binary data to the output WAV file
                with open(output_path, "wb") as out_file:
                    out_file.write(audio_bytes)
                return output_filename
            
        print(f"Sarvam TTS API Error (Status {response.status_code}): {response.text}")
        
    except Exception as e:
        print(f"Sarvam TTS Exception: {e}")

    # Fallback to pure sine wave beep if API fails or times out
    print("Generating fallback alert sound...")
    generate_fallback_wav(str(output_path))
    return output_filename
