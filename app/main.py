import tempfile
from pathlib import Path

from fastapi import FastAPI, HTTPException, UploadFile
from fastapi.responses import FileResponse

from app.explain import explain_text
from app.extract import extract_text

app = FastAPI(title="AI Resume Scorer")

STATIC = Path(__file__).parent / "static"
MAX_BYTES = 5 * 1024 * 1024          # refuse files bigger than 5 MB
MIN_TEXT_CHARS = 50                  # fewer characters than this = probably a scanned image


@app.get("/")
def home():
    """The web page."""
    return FileResponse(STATIC / "index.html")


@app.post("/api/score")
async def score_resume(file: UploadFile):
    """Receive a resume PDF and return its score, strengths and tips."""
    if not (file.filename or "").lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Please upload a PDF file.")

    data = await file.read()
    if len(data) > MAX_BYTES:
        raise HTTPException(status_code=413, detail="That file is too big. The limit is 5 MB.")

    # The PDF lives in a temporary folder that is deleted as soon as we have its text.
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        path = Path(folder) / "resume.pdf"
        path.write_bytes(data)
        try:
            text = extract_text(str(path))
        except Exception:
            raise HTTPException(status_code=400, detail="Sorry, that PDF could not be read.")

    if len(text.strip()) < MIN_TEXT_CHARS:
        raise HTTPException(
            status_code=422,
            detail="No text found in this PDF. If it is a scan or a photo, export a text-based PDF instead.",
        )
    return explain_text(text)