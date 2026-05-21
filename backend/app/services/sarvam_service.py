import os
import requests
from dotenv import load_dotenv
from app.services.retrieval_service import retrieve_relevant_schemes, detect_query_type
from app.services.prompt_service import build_prompt

# -------------------------------------------------------------
# 1. Environment Variables (Secret Management)
# -------------------------------------------------------------
# We use the python-dotenv library to read key-value pairs from a `.env` file 
# and load them into our system's environment variables. 
# This is a critical security best practice: it keeps sensitive credentials (like API keys)
# out of our source code, preventing them from being accidentally committed to GitHub.
load_dotenv()

# We securely retrieve the API key using `os.getenv`.
# If the variable is not found, it returns None.
SARVAM_API_KEY = os.getenv("SARVAM_API_KEY")

# -------------------------------------------------------------
# 2. Sarvam AI Service Function
# -------------------------------------------------------------
def generate_response(history: list) -> str:
    """
    Sends the compiled conversation history and optional retrieved schemes context 
    to the Sarvam AI Chat Completion API and returns the generated response.
    It orchestrates between general conversation and fact-grounded counseling.
    
    :param history: A list of dicts containing the chat history e.g., [{"role": "user", "content": "..."}]
    :return: The generated response text from Sarvam AI.
    """
    
    # -------------------------------------------------------------
    # 3. Secure Verification
    # -------------------------------------------------------------
    # We check if the API key is missing or set to the default placeholder.
    # This prevents the app from crashing and gives clear instructions to the user.
    if not SARVAM_API_KEY or SARVAM_API_KEY == "your_api_key_here":
        return (
            "⚠️ Sarvam AI API Key is missing or unconfigured. "
            "Please add your actual API key to the 'SARVAM_API_KEY' variable in your '.env' file "
            "located in the backend directory."
        )

    # The official Sarvam AI chat completions endpoint (OpenAI compatible format)
    endpoint = "https://api.sarvam.ai/v1/chat/completions"

    # -------------------------------------------------------------
    # 4. HTTP Headers
    # -------------------------------------------------------------
    # Headers provide essential metadata about the request to the server:
    # - "Authorization": Authenticates our request using the Bearer token scheme.
    # - "Content-Type": Notifies the server that we are sending the request body in JSON format.
    headers = {
        "Authorization": f"Bearer {SARVAM_API_KEY}",
        "Content-Type": "application/json"
    }

    # -------------------------------------------------------------
    # 5. Extract Latest User Message & Detect Query Intent
    # -------------------------------------------------------------
    user_message = ""
    for msg in reversed(history):
        if msg["role"] == "user":
            user_message = msg["content"]
            break
            
    # Detect if the query is a general question/greeting or a government scheme query
    query_type = detect_query_type(user_message)
    
    # -------------------------------------------------------------
    # 6. Retrieve Schemes (If Scheme Query)
    # -------------------------------------------------------------
    relevant_schemes = []
    if query_type == "government_scheme":
        relevant_schemes = retrieve_relevant_schemes(user_message)
        
    # -------------------------------------------------------------
    # 7. Generate API Messages payload using Prompt Service Layer
    # -------------------------------------------------------------
    # All prompt formatting, system instructions, transcript rendering,
    # and routing are delegated to build_prompt.
    messages = build_prompt(
        query_type=query_type,
        conversation_history=history,
        retrieved_schemes=relevant_schemes,
        latest_user_message=user_message
    )

    # The payload is the actual data we send to the server.
    # We specify the model and pass the compiled messages list.
    payload = {
        "model": "sarvam-30b",
        "messages": messages
    }

    # -------------------------------------------------------------
    # 8. API Request & Exception Handling
    # -------------------------------------------------------------
    try:
        # Perform the synchronous HTTP POST request to the Sarvam AI API
        response = requests.post(endpoint, json=payload, headers=headers)
        
        # Check if the API returned an HTTP error code (e.g. 401 Unauthorized, 404 Not Found, 500 Server Error)
        if response.status_code == 401:
            return "⚠️ Authentication failed. Please check if your Sarvam AI API Key is valid."
            
        elif response.status_code != 200:
            return f"⚠️ Sarvam AI API Error: Received status code {response.status_code}. Response: {response.text}"
            
        # Parse the JSON response received from the server
        response_data = response.json()
        
        # Extract the text content from the OpenAI-compatible response structure:
        # response_data -> "choices" (list) -> first element [0] -> "message" (dict) -> "content" (string)
        bot_reply = response_data["choices"][0]["message"]["content"]
        return bot_reply

    except requests.exceptions.RequestException as req_err:
        # Handles network issues like timeout, DNS failure, or lost connection
        return f"⚠️ Network Connection Error: Unable to reach Sarvam AI. Details: {req_err}"
        
    except (KeyError, IndexError, TypeError) as parse_err:
        # Handles cases where the JSON response structure is unexpected
        return f"⚠️ Failed to parse response from Sarvam AI. The API structure might have changed. Details: {parse_err}"
