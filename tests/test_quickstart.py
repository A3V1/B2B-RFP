"""Exercise first-run setup without reading the developer's .env or database."""
import os
from pathlib import Path
import subprocess
import sys

from docx import Document


def test_quickstart(tmp_path):
    root = Path(__file__).resolve().parents[1]
    env = dict(os.environ, PYTHONPATH=str(root), PYTHONUTF8="1")
    for key in ("DATABASE_URL", "UPLOAD_DIR", "OPENROUTER_API_KEY", "OPENROUTER_MODEL"):
        env.pop(key, None)

    for _ in range(2):
        subprocess.run(
            [sys.executable, "-m", "scripts.seed_new_schema"],
            cwd=tmp_path, env=env, check=True,
        )
    assert (tmp_path / "rfp.sqlite3").exists()

    doc = Document()
    doc.add_paragraph("Supply 100 metres of copper cable.")
    doc.save(tmp_path / "sample.docx")
    subprocess.run(
        [sys.executable, str(Path(__file__).resolve())],
        cwd=tmp_path, env=env, check=True,
    )


if __name__ == "__main__":
    from fastapi.testclient import TestClient
    from app.main import app
    from app.agents.matcher_agent import get_db_session
    from app.db.models import OEMProduct

    with get_db_session() as db:
        assert db.query(OEMProduct).count() > 0

    with TestClient(app) as client:
        assert "Upload RFP" in client.get("/").text
        assert client.get("/static/css/dashboard.css").status_code == 200
        assert client.get("/static/js/dashboard.js").status_code == 200
        upload = client.post("/api/v1/upload", files={"file": ("sample.docx", Path("sample.docx").read_bytes())})
        upload.raise_for_status()
        result = client.post("/api/v1/extract", params={"rfp_id": upload.json()["rfp_id"]})
        result.raise_for_status()
        assert "copper cable" in result.json()["text"]

        analysis = client.post("/api/v1/analyze/sync", params={"rfp_id": upload.json()["rfp_id"]})
        assert analysis.status_code == 503
        assert "OPENROUTER_API_KEY" in analysis.json()["detail"]
