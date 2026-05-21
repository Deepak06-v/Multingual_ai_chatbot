import os
import json
from pathlib import Path

# -------------------------------------------------------------
# 1. RAG-Style Architecture Basics & Hybrid AI Orchestration
# -------------------------------------------------------------
# What is a Hybrid AI Architecture?
# In a hybrid architecture, the chatbot has two operational modes:
# 1. General Conversational AI: Answering greetings, chitchat, or general queries using the 
#    LLM's internal pre-trained knowledge base.
# 2. Grounded Generation: Handling domain-specific queries (like government schemes) by pulling 
#    factual records from a database (schemes.json) and passing it as "ground truth context" to the LLM.
#
# Why Intent Detection is Essential:
# We want to avoid polluting the LLM's system prompt with massive context blocks for simple 
# messages like "Hello" or "Tell me a joke". By detecting if the user's intent is about a scheme, 
# we selectively run retrieval, saving latency, token costs, and keeping the model's focus precise.
#
# Grounded Generation vs General LLM Responses:
# - General LLM Responses: Rely on the model's parametric memory. Suitable for creative writing or translation.
# - Grounded Generation: Relies on external source documents. Critical for high-stakes information 
#   like government benefits, where hallucination (making up rules/eligibility criteria) is unacceptable.

def load_schemes() -> list:
    """
    Loads all government schemes from the data/schemes.json file.
    Uses Path relative to this file to resolve the location correctly.
    
    :return: A list of dictionary objects representing the schemes.
    """
    try:
        # Determine the directory of the current file (app/services/)
        current_dir = Path(__file__).resolve().parent
        
        # Navigate up to 'app/' then down to 'data/schemes.json'
        data_path = current_dir.parent / "data" / "schemes.json"
        
        with open(data_path, "r", encoding="utf-8") as file:
            return json.load(file)
    except Exception as e:
        # Graceful fallback: return empty list if file cannot be loaded
        print(f"Error loading schemes: {e}")
        return []


def detect_query_type(user_message: str) -> str:
    """
    Scans the user message for keywords related to government schemes.
    If a keyword is matched, it categorizes the intent as "government_scheme".
    Otherwise, it returns "general".
    
    :param user_message: The text input from the user.
    :return: Either "government_scheme" or "general".
    """
    query = user_message.lower()
    
    # List of keywords indicating scheme-related intent
    scheme_keywords = [
        "scheme", "scholarship", "farmer", "farm", "kisan", "crop", "agriculture", "land",
        "student", "study", "education", "school", "college", "matric", "women", "girl",
        "mother", "female", "gas", "cooking", "ujjwala", "vendor", "street", "loan",
        "shop", "seller", "svanidhi", "hawker", "welfare", "subsidy", "financial assistance",
        "support", "pension", "benefit", "apply", "register", "eligibility", "eligible"
    ]
    
    # Simple check to see if any keyword exists in the user's message
    if any(keyword in query for keyword in scheme_keywords):
        return "government_scheme"
        
    return "general"


def retrieve_relevant_schemes(user_message: str) -> list:
    """
    A lightweight, beginner-friendly retrieval engine.
    It scans the user message for specific keywords and filters the loaded schemes.
    
    - If user mentions "scholarship", "student", "study", "education" -> Returns student/scholarship schemes.
    - If user mentions "farmer", "farm", "kisan", "crop" -> Returns farmer schemes.
    - If user mentions "women", "girl", "mother", "female", "gas", "cooking", "ujjwala" -> Returns women/household schemes.
    - If user mentions "vendor", "street", "loan", "shop", "seller", "svanidhi" -> Returns vendor schemes.
    - If no specific match, returns all schemes as general context.
    
    :param user_message: The query text submitted by the user.
    :return: A list of schemes relevant to the user's query.
    """
    # Convert message to lowercase to make the search case-insensitive
    query = user_message.lower()
    all_schemes = load_schemes()
    relevant_schemes = []

    # Map keywords to specific categories or terms in our schemes
    # We inspect if the user query contains target words.
    
    # 1. Scholarship/Student matching
    is_student_query = any(word in query for word in ["scholarship", "student", "study", "education", "school", "college", "matric"])
    
    # 2. Farmer matching
    is_farmer_query = any(word in query for word in ["farmer", "farm", "kisan", "crop", "agriculture", "land"])
    
    # 3. Women matching
    is_women_query = any(word in query for word in ["women", "girl", "mother", "female", "gas", "cooking", "ujjwala", "bpl"])
    
    # 4. Vendor matching
    is_vendor_query = any(word in query for word in ["vendor", "street", "loan", "shop", "seller", "svanidhi", "hawker"])

    for scheme in all_schemes:
        scheme_id = scheme["id"]
        
        if is_student_query and scheme_id in ["pm-poshan-shakti", "national-means-cum-merit-scholarship"]:
            relevant_schemes.append(scheme)
        elif is_farmer_query and scheme_id == "pm-kisan":
            relevant_schemes.append(scheme)
        elif is_women_query and scheme_id == "pm-ujjwala-yojana":
            relevant_schemes.append(scheme)
        elif is_vendor_query and scheme_id == "pm-svanidhi":
            relevant_schemes.append(scheme)

    # Fallback: If the query does not match any category (e.g. "hi", "tell me about everything", "hello"),
    # we return all schemes so the assistant can inform the user about what's available.
    if not relevant_schemes:
        return all_schemes

    return relevant_schemes
