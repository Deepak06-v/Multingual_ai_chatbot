from pydantic import BaseModel

# A Pydantic model defines the structure of the data that the API expects to receive or send.
# Under the hood, Pydantic handles data validation, parsing, and type safety.

# ChatRequest: This is our Request Model.
# It defines the exact JSON structure that client applications (like a web frontend or mobile app) 
# must send when making a POST request to our chatbot endpoint.
class ChatRequest(BaseModel):
    # A unique identifier for the conversation session, useful for tracking chat history.
    session_id: str
    
    # The actual text message or question sent by the user to the chatbot.
    message: str


# ChatResponse: This is our Response Model.
# It defines the structured format that our API will return to the client.
# By declaring this, FastAPI guarantees that the outgoing response will conform to this schema, 
# and it automatically generates accurate API documentation showing the response format.
class ChatResponse(BaseModel):
    # The AI-generated or pre-programmed text reply that will be displayed to the user.
    response: str
