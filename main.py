from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from shazamio import Shazam
import tempfile, os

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
    finally:
        os.remove(tmp_path)
