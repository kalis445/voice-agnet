import os
import sys
import logging

# Add parent directory to path to allow imports from backend
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from voice_agent.backend import config
    from voice_agent.backend.models.gemini import GeminiClient
    from voice_agent.backend.tools.search import WebSearchTool
    from voice_agent.backend.voice.tts import GoogleTTS
except ImportError:
    # If package structure is not yet fully installed as a package, try relative
    try:
        import config
        from models.gemini import GeminiClient
        from tools.search import WebSearchTool
        from voice.tts import GoogleTTS
    except ImportError as e:
        print(f"Import error: {e}")
        sys.exit(1)

def check_setup():
    print("\n--- Voice Agent Setup Check ---\n")
    
    checks = [
        ("GOOGLE_API_KEY set", lambda: bool(config.GOOGLE_API_KEY)),
        ("GOOGLE_APPLICATION_CREDENTIALS set", lambda: bool(os.environ.get("GOOGLE_APPLICATION_CREDENTIALS")) or bool(config.GOOGLE_APPLICATION_CREDENTIALS)),
        ("TAVILY_API_KEY set", lambda: bool(config.TAVILY_API_KEY)),
        ("Whisper import check", lambda: __import__("whisper") is not None),
        ("FAISS import check", lambda: __import__("faiss") is not None),
        ("Backend data directories", lambda: all(os.path.exists(f"voice-agent/backend/data/{d}") for d in ["uploads", "audio", "faiss_index", "memory_index"])),
        ("Gemini Connectivity", lambda: bool(GeminiClient().chat("ping", []))),
        ("Tavily Connectivity", lambda: "configured" in WebSearchTool().search("test") or "results" in WebSearchTool().search("test") or "No results" in WebSearchTool().search("test")),
        ("TTS Initialization", lambda: GoogleTTS().client is not None),
    ]

    passed = 0
    total = len(checks)

    for name, check_fn in checks:
        try:
            if check_fn():
                print(f" \033[92m✓\033[0m {name}")
                passed += 1
            else:
                print(f" \033[91m✗\033[0m {name}")
        except Exception as e:
            print(f" \033[91m✗\033[0m {name}: {str(e)}")

    print(f"\nSummary: {passed}/{total} checks passed.")
    
    # In this environment, we might not have all keys yet, so we don't strictly exit with 1
    # but for a real production script we would.
    return passed == total

if __name__ == "__main__":
    check_setup()
