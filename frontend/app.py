import streamlit as st
import requests
import logging

# ============================================================
# LOGGING CONFIGURATION FOR DEBUGGING
# ============================================================
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

# -------------------------------------------------------------
# 1. Page Configuration & Setup
# -------------------------------------------------------------
# Set up a premium page title, icon, and layout.
st.set_page_config(
    page_title="Government Schemes AI Counselor",
    page_icon="🇮🇳",
    layout="wide"  # Wide layout provides more space for long responses
)

# Render the application header
st.title("🇮🇳 Government Schemes AI Counselor")
st.markdown(
    """
    Welcome! This AI-powered assistant helps you discover, understand, and apply for 
    various government schemes. You can ask questions via **Text** using the input bar 
    below, or use the **Voice Input** panel in the sidebar.
    """
)

# Backend service endpoints
CHAT_API_URL = "http://127.0.0.1:8000/chat"
VOICE_API_URL = "http://127.0.0.1:8000/voice-chat"
SESSION_ID = "test_session"

# -------------------------------------------------------------
# 2. Streamlit session_state (Chat History)
# -------------------------------------------------------------
# We initialize the conversation history list if it doesn't exist yet.
# Each entry will look like:
# - {"role": "user", "content": "..."}
# - {"role": "assistant", "content": "...", "audio_url": "..." (optional)}
if "messages" not in st.session_state:
    st.session_state.messages = []

# -------------------------------------------------------------
# 3. Sidebar - Multilingual Voice Input Support
# -------------------------------------------------------------
# We leverage Streamlit's sidebar layout to house the voice features,
# keeping the main conversational view clean and focused.
with st.sidebar:
    st.header("🎤 Voice Assistant")
    st.write("Record or upload your question in **English**, **Hindi (हिंदी)**, or **Kannada (ಕನ್ನಡ)**.")
    
    # Check if the premium recording widget `st.audio_input` is supported (Streamlit 1.37.0+)
    # Otherwise, fallback to the standard `st.file_uploader` widget.
    audio_file = None
    if hasattr(st, "audio_input"):
        audio_file = st.audio_input("Record your query:")
    else:
        audio_file = st.file_uploader(
            "Upload audio file (.wav, .mp3, .m4a):", 
            type=["wav", "mp3", "m4a", "ogg"]
        )

    # Submit Button for Voice Processing
    if audio_file is not None:
        if st.button("Submit Voice Query", use_container_width=True):
            with st.spinner("Processing speech..."):
                try:
                    # Prepare the audio file binary payload for the multipart request
                    files = {
                        "file": (audio_file.name, audio_file.read(), audio_file.type)
                    }
                    data = {
                        "session_id": SESSION_ID
                    }
                    
                    # POST to the FastAPI backend voice endpoint
                    response = requests.post(VOICE_API_URL, files=files, data=data)
                    
                    if response.status_code == 200:
                        result = response.json()
                        recognized_text = result.get("recognized_text", "")
                        bot_reply = result.get("response", "")
                        audio_url = result.get("audio_url", "")
                        
                        # Add user speech transcription and assistant response with voice playback URL to history
                        st.session_state.messages.append({
                            "role": "user", 
                            "content": f"🎤 *Voice query:* {recognized_text}"
                        })
                        st.session_state.messages.append({
                            "role": "assistant", 
                            "content": bot_reply,
                            "audio_url": audio_url
                        })
                        # Force refresh to update the main conversation pane
                        st.rerun()
                    else:
                        st.error(f"Backend returned error {response.status_code}: {response.text}")
                        
                except requests.exceptions.ConnectionError:
                    st.error("⚠️ Connection Error: Is the FastAPI server running on http://127.0.0.1:8000?")
                except Exception as ex:
                    st.error(f"Failed to process voice query: {ex}")

# -------------------------------------------------------------
# 4. Chat Rendering (Main Panel)
# -------------------------------------------------------------
# Iterate over saved message list and render bubbles.
# If an assistant message contains an 'audio_url', we embed the 
# HTML audio player directly underneath the text bubble.
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        # Use st.markdown() for better rendering of long responses
        # st.write() can truncate long text unexpectedly
        st.markdown(msg["content"])
        if msg.get("audio_url"):
            # Renders a sleek HTML audio element natively in the message container
            st.audio(msg["audio_url"])

# -------------------------------------------------------------
# 5. Handling Text Messages (Send Input)
# -------------------------------------------------------------
if user_query := st.chat_input("Ask me about any scheme (e.g., PM-Kisan, PMJDY)..."):
    
    # Render and append user query to history
    with st.chat_message("user"):
        st.markdown(user_query)
    st.session_state.messages.append({"role": "user", "content": user_query})
    
    # Process text query through normal chat API
    with st.spinner("Thinking..."):
        payload = {
            "session_id": SESSION_ID,
            "message": user_query
        }
        
        try:
            response = requests.post(CHAT_API_URL, json=payload)
            if response.status_code == 200:
                data = response.json()
                bot_reply = data.get("response", "").strip()
                
                # ============================================================
                # VALIDATION: Ensure response is not empty or truncated
                # ============================================================
                if not bot_reply:
                    logger.warning("[RESPONSE_VALIDATION] Backend returned empty response")
                    bot_reply = "Sorry, I couldn't generate a response. Please try rephrasing your question."
                else:
                    logger.info(f"[RESPONSE_RECEIVED] Got response of {len(bot_reply)} characters")
            else:
                bot_reply = f"Error: Received status code {response.status_code} from backend."
                logger.error(f"[API_ERROR] Backend returned status {response.status_code}")
                
        except requests.exceptions.ConnectionError:
            bot_reply = "⚠️ Unable to connect to the backend server. Please make sure the FastAPI server is running on http://127.0.0.1:8000."
            logger.error("[CONNECTION_ERROR] Could not connect to backend")
        except Exception as e:
            bot_reply = f"⚠️ An error occurred: {str(e)}"
            logger.error(f"[UNEXPECTED_ERROR] {str(e)}")
            
    # Render the assistant response (Text Only for typing interface)
    with st.chat_message("assistant"):
        # Use st.markdown() instead of st.write() for better rendering of long text
        # st.write() has more aggressive truncation, while st.markdown() preserves all content
        logger.info(f"[FRONTEND_DEBUG] Displaying response of length: {len(bot_reply)}")
        st.markdown(bot_reply)
        
    st.session_state.messages.append({"role": "assistant", "content": bot_reply})
