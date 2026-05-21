# -------------------------------------------------------------
# 1. In-Memory Session Storage
# -------------------------------------------------------------
# We use a standard Python dictionary to store chat histories in memory.
# In a production app, you would typically use a database (like Redis or PostgreSQL) 
# so that memory persists when the server restarts.
#
# Structure of the dictionary:
# {
#   "session_id_123": {
#       "history": [
#           {"role": "user", "content": "I need scholarship help"},
#           {"role": "assistant", "content": "Sure, are you a school or college student?"}
#       ]
#   }
# }
sessions = {}

# -------------------------------------------------------------
# 2. Session Helper Functions
# -------------------------------------------------------------

def get_session(session_id: str) -> dict:
    """
    Retrieves the session data dictionary for the given session ID.
    If the session does not exist, it is initialized with an empty history list.
    
    :param session_id: The unique identifier for the user session.
    :return: The session dictionary containing 'history'.
    """
    if session_id not in sessions:
        # Initialize an empty conversation history for new sessions
        sessions[session_id] = {"history": []}
    return sessions[session_id]


def add_message(session_id: str, role: str, content: str) -> None:
    """
    Appends a new message to the chat history of a specific session.
    
    :param session_id: The unique identifier for the user session.
    :param role: The sender of the message ("user" or "assistant").
    :param content: The actual text content of the message.
    """
    session = get_session(session_id)
    session["history"].append({
        "role": role,
        "content": content
    })


def get_history(session_id: str) -> list:
    """
    Retrieves the chronological list of messages in a given session.
    
    :param session_id: The unique identifier for the user session.
    :return: A list of message dictionaries, each having 'role' and 'content'.
    """
    session = get_session(session_id)
    return session["history"]
