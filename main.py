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
        return {
            "title": track.get("title"),
            "artist": track.get("subtitle"),
            "bytes_received": len(data),
            "raw_keys": list(out.keys())
        }
    except Exception as e:
        return {"error": str(e), "title": None, "artist": None}
    finally:
        os.remove(tmp_path)
