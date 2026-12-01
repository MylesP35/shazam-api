import os
import imageio_ffmpeg

# Add bundled ffmpeg to system PATH before importing shazamio
ffmpeg_path = imageio_ffmpeg.get_ffmpeg_exe()
os.environ["PATH"] += os.pathsep + os.path.dirname(ffmpeg_path)
os.environ["FFMPEG_BINARY"] = ffmpeg_path

from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from shazamio import Shazam
import tempfile

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
shazam = Shazam()

@app.post("/recognize")
async def recognize(file: UploadFile = File(...)):
    with tempfile.NamedTemporaryFile(delete=False, suffix=".webm") as tmp:
        tmp.write(await file.read())
        tmp_path = tmp.name
    try:
        out = await shazam.recognize(tmp_path)
        track = out.get("track", {})
        return {
            "title": track.get("title"),
            "artist": track.get("subtitle")
        }
    except Exception as e:
        return {"error": str(e), "title": None, "artist": None}
    finally:
        os.remove(tmp_path)
