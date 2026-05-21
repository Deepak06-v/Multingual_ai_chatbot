# Multilingual AI Government Schemes & Scholarships Chatbot

An AI-first multilingual conversational chatbot that helps Indian citizens discover government schemes and scholarships using natural language interaction.

The chatbot behaves like an AI government welfare counselor instead of a keyword-based search engine.

Built using:
- FastAPI
- Streamlit
- Sarvam AI
- Session Memory
- Prompt Engineering
- Voice Input & Output

---

# Features

## Conversational AI Chatbot

The chatbot:
- understands natural conversations
- asks follow-up questions dynamically
- reasons conversationally about eligibility
- explains schemes naturally
- supports multilingual interaction

Example:

User:
```text
I need scholarship help
```

Bot:
```text
Sure. Are you a school student or college student?
```

---

# Multilingual Support

Supports:
- English
- Hindi
- Kannada

Examples:

```text
मुझे छात्रवृत्ति चाहिए
```

```text
ನನಗೆ ವಿದ್ಯಾರ್ಥಿವೇತನ ಬೇಕು
```

---

# Voice Support

The chatbot supports:
- Speech-to-Text
- Text-to-Speech
- Multilingual voice interaction

Users can:
- speak queries
- receive spoken AI responses

---

# AI-First Architecture

The project avoids:
- giant keyword systems
- rigid if-else flows
- hardcoded conversation trees

Instead:
- Sarvam AI drives the conversation
- backend provides memory and structured scheme data

---

# Tech Stack

## Backend
- FastAPI
- Python

## Frontend
- Streamlit

## AI Layer
- Sarvam AI

## Voice Layer
- Speech-to-Text
- Text-to-Speech

---

# Current Project Status

## Completed (Up to Step 9)

- FastAPI backend
- Streamlit frontend
- Sarvam AI integration
- Session memory
- Prompt engineering layer
- Structured scheme dataset
- Retrieval layer
- Hybrid AI behavior
- Voice input/output support

---

# Upcoming

## Step 10
- Semantic Retrieval
- Embeddings
- FAISS Vector Search
- Advanced RAG pipeline

---

# Project Architecture

```text
User
   ↓
Streamlit Frontend
   ↓
FastAPI Backend
   ↓
Session Memory
   ↓
Scheme Retrieval
   ↓
Prompt Engineering Layer
   ↓
Sarvam AI
   ↓
Conversational Response
```

---

# Folder Structure

```text
project-root/
│
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   │
│   │   ├── routes/
│   │   │   └── chat.py
│   │   │
│   │   ├── services/
│   │   │   ├── sarvam_service.py
│   │   │   ├── session_service.py
│   │   │   ├── retrieval_service.py
│   │   │   ├── prompt_service.py
│   │   │   └── voice_service.py
│   │   │
│   │   ├── models/
│   │   │   └── schemas.py
│   │   │
│   │   └── data/
│   │       └── schemes.json
│   │
│   ├── requirements.txt
│   └── .env
│
├── frontend/
│   ├── app.py
│   └── requirements.txt
│
├── README.md
└── .gitignore
```

---

# Setup Instructions

# 1. Clone Repository

```bash
git clone <your_repository_url>
cd <project_folder>
```

---

# 2. Create Virtual Environment

```bash
python -m venv venv
```

Activate:

## Windows

```bash
venv\Scripts\activate
```

## Linux/Mac

```bash
source venv/bin/activate
```

---

# Backend Setup

## 3. Install Backend Dependencies

```bash
cd backend
pip install -r requirements.txt
```

---

# 4. Configure Environment Variables

Create a `.env` file inside backend directory:

```env
SARVAM_API_KEY=your_api_key_here
```

---

# 5. Run Backend Server

```bash
uvicorn app.main:app --reload
```

Backend URL:
```text
http://127.0.0.1:8000
```

Swagger Docs:
```text
http://127.0.0.1:8000/docs
```

---

# Frontend Setup

## 6. Install Frontend Dependencies

```bash
cd frontend
pip install -r requirements.txt
```

---

# 7. Run Streamlit Frontend

```bash
streamlit run app.py
```

---

# Example Conversation

User:
```text
I need scholarship help
```

Bot:
```text
Sure. Are you a school student or college student?
```

User:
```text
College student
```

Bot:
```text
What is your approximate family income?
```

---

# How the System Works

## Step 1 — User Message

User sends:
```text
I need scholarship help
```

---

## Step 2 — Session Memory

The system maintains:
- conversation history
- user context

---

## Step 3 — Scheme Retrieval

Relevant schemes are retrieved from:
```text
schemes.json
```

---

## Step 4 — Prompt Engineering

The prompt includes:
- conversation history
- scheme context
- system instructions

---

## Step 5 — Sarvam AI Response

Sarvam AI:
- reasons conversationally
- asks follow-up questions
- explains eligibility naturally

---

# Key AI Concepts Used

- Conversational AI
- Prompt Engineering
- Retrieval-Augmented Generation (RAG)
- Session Memory
- Multilingual NLP
- Voice AI

---

# Future Improvements

- Semantic retrieval with embeddings
- FAISS vector database
- OCR document verification
- Real-time government API integration
- User authentication
- Cloud deployment

---

# Disclaimer

This project is built for educational and demonstration purposes.

Users should verify final eligibility and application details from official government portals.