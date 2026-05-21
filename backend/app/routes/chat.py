from fastapi import APIRouter
from app.models.schemas import ChatRequest, ChatResponse
from app.services.sarvam_service import generate_response
from app.services.session_service import add_message, get_history

# An APIRouter is used to group related API endpoints together.
# Think of it as a "mini-FastAPI" instance that helps in keeping the code modular.
# Instead of mounting every route directly on the main app, we can group chat-related 
# routes under this router and then register this single router inside our main app file.
router = APIRouter(
    tags=["Chat Interface"]  # Tags help group routes visually in the auto-generated Swagger UI (/docs).
)

# Define a POST endpoint at "/chat".
# - `response_model=ChatResponse` ensures that the returned dictionary matches the structure of ChatResponse.
# - The parameter `request: ChatRequest` instructs FastAPI to automatically parse the incoming JSON request 
#   body into our ChatRequest Pydantic model.
@router.post("/chat", response_model=ChatResponse)
async def chat_with_bot(request: ChatRequest):
    """
    Endpoint to receive user queries and return chatbot responses.
    
    - **session_id**: Unique ID for the current chat session.
    - **message**: The question or query sent by the user.
    """
    # 1. Save the incoming user message to the session's memory
    add_message(request.session_id, "user", request.message)
    
    # 2. Retrieve the complete conversation history for this session
    conversation_history = get_history(request.session_id)
    
    # 3. Call the Sarvam AI service, passing the complete context (history) rather than just the latest message.
    ai_reply = generate_response(conversation_history)
    
    # 4. Save the generated AI response back into the session's memory so it persists for future turns
    add_message(request.session_id, "assistant", ai_reply)
    
    # 5. Return the response to the user client
    return ChatResponse(response=ai_reply)


