# Voice-Powered AI Agent

A sophisticated AI agent capable of voice interaction, web search, document QA, and memory.

## Architecture Overview

1. **Mic Input**: Captures user speech in the frontend.
2. **STT (Whisper)**: Transcribes audio to text using OpenAI Whisper.
3. **Intent Recognition (Gemini)**: Analyzes user intent and parameters.
4. **Agent Logic (LangGraph)**: Manages state and determines transitions between tools.
5. **Tool Execution**: Executes specialized tools (Web Search, Doc QA, Gmail, Memory).
6. **TTS (Google Cloud)**: Converts agent's text response back to speech.

## Setup Instructions

### Backend
1. Clone the repository.
2. Navigate to `backend/`.
3. Create a virtual environment: `python -m venv venv`.
4. Install dependencies: `pip install -r ../requirements.txt`.
5. Configure `.env` based on `.env.example`.
6. Run the server: `uvicorn main:app --reload`.

### Frontend
1. Navigate to `frontend/`.
2. Install dependencies: `npm install`.
3. Run the dev server: `npm run dev`.
