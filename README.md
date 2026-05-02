# 🎙️ AI Voice Agent

A high-performance, real-time voice assistant powered by **Gemini**, **Whisper**, and **LangGraph**. Features multi-tool capabilities including web search, document QA, and email automation.

---

## 🚀 Quick Start

1. **Configure Environment**
   - Create a `.env` file in the root.
   - Add your API keys (Gemini, Tavily).
   - Download your Google Cloud Service Account JSON for Text-to-Speech.
   - Set `GOOGLE_APPLICATION_CREDENTIALS=/path/to/your/key.json`.

2. **Run All Systems**
   ```bash
   chmod +x start.sh
   ./start.sh
   ```

3. **Access the UI**
   Open [http://localhost:5173](http://localhost:5173) and start speaking!

---

## 🛠️ Features & Tools

- **STT (Speech-to-Text)**: Local OpenAI Whisper for low-latency transcription.
- **TTS (Text-to-Speech)**: High-quality Google Cloud Neural2 voices.
- **RAG (Document QA)**: Upload PDFs/Text files to `backend/data/uploads` to search them via voice.
- **Web Search**: Real-time information retrieval via Tavily.
- **Email**: Draft and send emails using Gmail API.
- **Memory**: Persistent conversation memory using FAISS vector storage.

---

## 🧪 Testing Individual Modules

If you encounter issues, you can test each component in isolation:

```bash
python3 voice-agent/backend/voice/stt.py        # Test Whisper
python3 voice-agent/backend/models/gemini.py    # Test LLM
python3 voice-agent/backend/tools/search.py     # Test Tavily
python3 voice-agent/backend/voice/tts.py        # Test Google TTS
python3 voice-agent/backend/check_setup.py      # Run full system check
```

---

## 🔍 Troubleshooting

| Error | Fix |
|-------|-----|
| `GOOGLE_APPLICATION_CREDENTIALS not found` | Ensure the path in `.env` is absolute and points to a valid JSON file. |
| `Whisper model loading loop` | Ensure you have enough disk space (~5GB) and RAM (~4GB) for the model. |
| `FAISS index not found` | You must upload at least one document via `/upload-docs` before using Doc QA. |
| `Gmail auth failed` | Enable the Gmail API in Google Cloud Console & place `credentials.json` in `backend/data/`. |

---

## 🛡️ Security
Security rules for the backend are handled via FastAPI CORS and secure tool execution. Never share your `.env` file or Google Cloud service account keys.
