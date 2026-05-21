import os
# Import the FastAPI class from the fastapi library
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

# Import the routers we defined in routes/
from app.routes.chat import router as chat_router
from app.routes.voice import router as voice_router

# Initialize our FastAPI application.
# This app instance will be the main entry point to register routes and handle requests.
app = FastAPI(
    title="Multilingual Government Schemes Chatbot API",
    description="Backend API for the AI-first Multilingual Government Schemes Chatbot",
    version="0.1.0"
)

# Ensure the static files directory exists
os.makedirs("static", exist_ok=True)

# Mount the static directory to serve generated audio files
# Any file inside backend/static/ can be accessed via http://127.0.0.1:8000/static/<filename>
app.mount("/static", StaticFiles(directory="static"), name="static")

# Register the routers.
# The app.include_router() method takes our APIRouters and registers them into the main application.
app.include_router(chat_router)
app.include_router(voice_router)

# Define a route handler for the root URL ("/").
@app.get("/")
async def read_root():
    # Return a simple JSON response confirming that the API is running successfully.
    return {
        "message": "Government Scheme Chatbot API Running"
    }
