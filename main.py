from fastapi import FastAPI, UploadFile, File
from PIL import Image
import imagehash
import shutil
import os

app = FastAPI()

UPLOAD_DIR = "temp/"
REFERENCE_DIR = "assets/"

@app.post("/compare/")
async def compare_image(file: UploadFile = File(...)):
    user_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(user_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    user_hash = imagehash.phash(Image.open(user_path))
    best_match = None
    best_score = 0

    for filename in os.listdir(REFERENCE_DIR):
        ref_path = os.path.join(REFERENCE_DIR, filename)
        if not filename.lower().endswith(('.jpg', '.jpeg', '.png')):
            continue
        ref_hash = imagehash.phash(Image.open(ref_path))
        similarity = 100 - (user_hash - ref_hash)
        if similarity > best_score:
            best_score = similarity
            best_match = filename

    result = {
        "result": "Valid" if best_score >= 90 else "Invalid",
        "match": best_match,
        "score": best_score
    }

    return result
