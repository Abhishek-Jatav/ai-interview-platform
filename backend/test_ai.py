import shutil
from pydantic import BaseModel
from app.ai.gemini_client import generate_structured
from app.ai.transcription_service import _get_model

print("1. FFmpeg:", shutil.which("ffmpeg") or "NOT FOUND")

class Reply(BaseModel):
    answer: str

try:
    generate_structured(prompt="Say hello", response_schema=Reply)
    print("2. Gemini: OK")
except Exception as e:
    print("2. Gemini FAILED:", e)

try:
    _get_model()
    print("3. Speech model: OK")
except Exception as e:
    print("3. Speech model FAILED:", e)
