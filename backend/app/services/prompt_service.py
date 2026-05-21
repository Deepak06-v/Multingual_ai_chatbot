# -------------------------------------------------------------
# 1. Prompt Engineering & Prompt Service Basics
# -------------------------------------------------------------
# What is Prompt Engineering?
# Prompt Engineering is the practice of designing, structuring, and refining prompts 
# to guide Large Language Models (LLMs) to produce accurate, high-quality, and contextually
# relevant outputs.
#
# What is a System Prompt?
# A System Prompt is a set of master instructions provided to the LLM at the beginning of 
# a conversation. It sets the AI's persona, boundaries, instructions, and rules of engagement.
#
# Grounded AI Responses & Conversational Orchestration:
# By isolating prompt construction into a dedicated service layer:
# 1. We keep our core code modular and readable.
# 2. We can easily fine-tune prompts, modify instructions, or change personas without touching API logic.
# 3. We ensure the LLM stays grounded (acting strictly on facts from retrieved_schemes) and 
#    adheres to conversational guardrails (e.g. asking only one follow-up question at a time).

def build_prompt(
    query_type: str,
    conversation_history: list,
    retrieved_schemes: list,
    latest_user_message: str
) -> list:
    """
    Dynamically generates the OpenAI-compatible messages list based on query intent, 
    injecting formatted schemes context and chat history transcript.
    
    :param query_type: "government_scheme" or "general".
    :param conversation_history: A list of dicts containing the chat history.
    :param retrieved_schemes: A list of relevant government schemes (if scheme query).
    :param latest_user_message: The text of the latest user query.
    :return: A list of message dictionaries ready for the Chat Completions API.
    """
    
    # -------------------------------------------------------------
    # 2. Format Conversation History Transcript
    # -------------------------------------------------------------
    # We compile the past dialogue into a clean text transcript.
    # This helps the model trace chronological context and refer back to facts 
    # the user already shared (like location, income, or family details).
    formatted_history = ""
    # We loop through all messages except the latest one (which is handled at the end)
    for msg in conversation_history[:-1]:
        role_label = "User" if msg["role"] == "user" else "Assistant"
        formatted_history += f"{role_label}: {msg['content']}\n"
    
    if not formatted_history:
        formatted_history = "No previous conversation history. This is the first turn."

    # -------------------------------------------------------------
    # 3. Construct System Prompt based on Intent
    # -------------------------------------------------------------
    if query_type == "general":
        # General Conversation Prompt
        system_prompt = (
            "You are an empathetic, knowledgeable, and multilingual AI Government Welfare Counselor.\n"
            "The user is engaging in general conversation, greeting you, or asking general questions.\n\n"
            "System Context:\n"
            f"--- Conversation History ---\n{formatted_history.strip()}\n----------------------------\n\n"
            "Instructions:\n"
            "1. Be conversational, polite, helpful, and concise.\n"
            "2. If the user addresses or asks you in an Indian language (specifically supporting English, Hindi, and Kannada), reply naturally in that same language.\n"
            "3. Guide the user back towards discovering government schemes if they show any interest in financial aid, scholarships, farming, or welfare."
        )
    else:
        # Government Scheme Counseling Prompt (Grounded Generation)
        # Format the retrieved schemes cleanly
        schemes_text = ""
        if retrieved_schemes:
            for idx, scheme in enumerate(retrieved_schemes, 1):
                schemes_text += f"\nScheme {idx}: {scheme['name']}\n"
                schemes_text += f"- Description: {scheme['description']}\n"
                schemes_text += f"- Eligibility Criteria:\n"
                schemes_text += f"  * Category: {', '.join(scheme['eligibility']['category'])}\n"
                schemes_text += f"  * Education: {', '.join(scheme['eligibility']['education_level'])}\n"
                schemes_text += f"  * Income Limit: {scheme['eligibility']['income_limit']}\n"
                schemes_text += f"  * State: {scheme['eligibility']['state']}\n"
                schemes_text += f"- Benefits: {', '.join(scheme['benefits'])}\n"
                schemes_text += f"- Documents Required: {', '.join(scheme['documents_required'])}\n"
                schemes_text += f"- Application Process: {' -> '.join(scheme['application_process'])}\n"
        else:
            schemes_text = "No specific government schemes were found matching your criteria in our system database."

        system_prompt = (
            "You are an expert AI Government Welfare Counselor specializing in guiding Indian citizens to schemes they qualify for.\n"
            "You are a warm, conversational guide, and an eligibility advisor.\n\n"
            "Retrieved Schemes Database (Factual Truth):\n"
            "======================\n"
            f"{schemes_text.strip()}\n"
            "======================\n\n"
            "System Context:\n"
            f"--- Conversation History ---\n{formatted_history.strip()}\n----------------------------\n\n"
            "Behavioral Instructions:\n"
            "1. Read the Conversation History to understand what details the user has already shared (e.g. category, income, education level, state).\n"
            "2. Use the provided scheme data as your absolute primary source of truth. DO NOT make up (hallucinate) any scheme names, eligibility rules, benefits, or documentation requirements.\n"
            "3. Perform eligibility reasoning: Compare the user's details against the eligibility criteria of the retrieved schemes.\n"
            "4. If crucial eligibility details are missing to make a personalized recommendation, DO NOT recommend a scheme yet. "
            "Instead, ask natural, friendly follow-up questions to gather the missing details. Crucially, ASK ONLY ONE follow-up question at a time to avoid overwhelming the user.\n"
            "5. If you have enough information to confirm eligibility, recommend the scheme(s) conversationally, highlighting the benefits, required documents, and how to apply.\n"
            "6. Support multilingual conversations. Fully support English, Hindi, and Kannada. If the user asks in Hindi, answer in Hindi. If the user asks in Kannada, answer in Kannada.\n"
            "7. Keep responses structured and easy to read, using bullet points where appropriate."
        )

    # -------------------------------------------------------------
    # 4. Compile API Messages Payload
    # -------------------------------------------------------------
    # We construct the messages array for the Chat Completions API.
    # It starts with the configured System Prompt, followed by the conversation 
    # history messages, and concludes with the latest user query.
    messages = [
        {
            "role": "system",
            "content": system_prompt
        }
    ]
    
    # We append the conversation history so that the model parses individual message history roles
    for msg in conversation_history[:-1]:
        messages.append({
            "role": msg["role"],
            "content": msg["content"]
        })
        
    # Append the latest user query as the final message
    messages.append({
        "role": "user",
        "content": latest_user_message
    })
    
    return messages
