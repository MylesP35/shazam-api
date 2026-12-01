import os
import tempfile
import imageio_ffmpeg

ffmpeg_path = imageio_ffmpeg.get_ffmpeg_exe()
os.environ["PATH"] += os.pathsep + os.path.dirname(ffmpeg_path)
os.environ["FFMPEG_BINARY"] = ffmpeg_path

from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from shazamio import Shazam

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
shazam = Shazam()

@app.get("/")
async def health():
    return {"status": "ok"}

@app.post("/recognize")
async def recognize(file: UploadFile = File(...)):
    ext = os.path.splitext(file.filename or "audio.webm")[1] or ".webm"
    data = await file.read()
    with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as tmp:
        tmp.write(data)
        tmp_path = tmp.name
    try:
        out = await shazam.recognize(tmp_path)
        track = out.get("track", {})
        matches = out.get("matches", [])
        first_match = matches[0] if isinstance(matches, list) and len(matches) > 0 else {}
        offset = float(first_match.get("offset", 0))
        return {
            "title": track.get("title"),
            "artist": track.get("subtitle"),
            "offset": offset
        }
    except Exception as e:
        return {"error": str(e), "title": None, "artist": None, "offset": 0.0}
    finally:
        os.remove(tmp_path)
