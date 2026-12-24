"""Multipart integration smoke tests; no external AI services required."""
import unittest

from fastapi import FastAPI, File, UploadFile
from fastapi.testclient import TestClient

app = FastAPI()

@app.post("/upload")
async def upload(file: UploadFile = File(...)):
    return {"filename": file.filename, "contents": (await file.read()).decode("utf-8")}

class MultipartUploadTest(unittest.TestCase):
    def test_file_upload(self):
        with TestClient(app) as client:
            response = client.post("/upload", files={"file": ("sample.txt", b"hello", "text/plain")})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"filename": "sample.txt", "contents": "hello"})

    def test_missing_file(self):
        with TestClient(app) as client:
            response = client.post("/upload")
        self.assertEqual(response.status_code, 422)

if __name__ == "__main__":
    unittest.main()
