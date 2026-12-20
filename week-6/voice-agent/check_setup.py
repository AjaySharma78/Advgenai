"""Check your laptop is ready for Day 3. Run:  uv run check_setup.py   (or: python check_setup.py)

Every line should say PASS. A NOT YET line says what to fix.
"""
import importlib
import os
import socket
import sys
import urllib.error
import urllib.request

ok = True


def check(name, passed, fix=""):
    global ok
    ok = ok and passed
    print(f"{'PASS   ' if passed else 'NOT YET'}  {name}" + ("" if passed else f"\n         -> {fix}"))


def key_works(url, header):
    """One small request with the key: True if the service accepts it, else the reason."""
    request = urllib.request.Request(url, headers={"Authorization": header, "User-Agent": "advgenai-check-setup"})
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            return response.status == 200 or f"HTTP {response.status}"
    except urllib.error.HTTPError as e:
        return f"HTTP {e.code}" + (": the key is wrong" if e.code in (401, 403) else "")
    except OSError as e:
        return f"no connection ({e})"


check(f"Python {sys.version.split()[0]}", sys.version_info >= (3, 11), "install Python 3.11 or newer, or use uv (see README.md)")

missing = []
for module in ["pipecat", "pipecat.transports.smallwebrtc.transport", "pipecat.runner.run",
               "pipecat.services.deepgram.stt", "langchain.agents", "langchain_groq", "langgraph", "dotenv"]:
    try:
        importlib.import_module(module)
    except Exception as e:  # an ImportError, or a library that fails while loading
        missing.append(f"{module} ({type(e).__name__})")
check("packages", not missing, "missing: " + ", ".join(missing) + ". Run: uv sync   (or: pip install -r requirements.txt)")

if not missing:
    from dotenv import load_dotenv
    load_dotenv(override=True)
groq, deepgram = os.getenv("GROQ_API_KEY", "").strip(), os.getenv("DEEPGRAM_API_KEY", "").strip()
check("GROQ_API_KEY in .env", bool(groq), "copy .env.example to .env and paste your key from console.groq.com")
check("DEEPGRAM_API_KEY in .env", bool(deepgram), "paste your key from console.deepgram.com into .env")
if groq:
    answer = key_works("https://api.groq.com/openai/v1/models", "Bearer " + groq)
    check("Groq accepts the key", answer is True, f"{answer}. Copy the key again from console.groq.com")
if deepgram:
    answer = key_works("https://api.deepgram.com/v1/projects", "Token " + deepgram)
    check("Deepgram accepts the key", answer is True, f"{answer}. Copy the key again from console.deepgram.com")

if not missing:
    try:
        from pipecat.audio.turn.smart_turn.local_smart_turn_v3 import LocalSmartTurnAnalyzerV3
        from pipecat.audio.vad.silero import SileroVADAnalyzer
        SileroVADAnalyzer(), LocalSmartTurnAnalyzerV3()
        check("Silero VAD and Smart Turn load (they run on your laptop)", True)
    except Exception as e:
        check("Silero VAD and Smart Turn load", False, f"{type(e).__name__}: {e}")

with socket.socket() as s:
    free = s.connect_ex(("127.0.0.1", 7860)) != 0
check("port 7860 is free", free, "another bot is still running: stop it (Ctrl+C), or start this one with --port 7861")

print("\nReady for class: run  uv run bot.py  and open http://localhost:7860/client" if ok else "\nFix the NOT YET lines, then run this again.")
