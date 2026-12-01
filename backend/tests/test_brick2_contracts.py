"""Automated tests for LEGO Brick 2: Demo contracts, PDF upload, Clause Risk & Cross-Clause Trap Graph."""
from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import app


def _build_minimal_pdf(lines: list[str]) -> bytes:
    """Create a valid 1-page PDF in memory so we can test real binary PDF upload end-to-end."""
    escaped = [line.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)") for line in lines]
    text_ops = ["BT", "/F1 11 Tf", "50 760 Td", "16 TL"]
    for idx, line in enumerate(escaped):
        if idx == 0:
            text_ops.append(f"({line}) Tj")
        else:
            text_ops.append(f"T* ({line}) Tj")
    text_ops.append("ET")
    stream_bytes = "\n".join(text_ops).encode("latin-1", errors="replace")

    objects = [
        b"1 0 obj << /Type /Catalog /Pages 2 0 R >> endobj\n",
        b"2 0 obj << /Type /Pages /Kids [3 0 R] /Count 1 >> endobj\n",
        b"3 0 obj << /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >> endobj\n",
        f"4 0 obj << /Length {len(stream_bytes)} >> stream\n".encode("ascii") + stream_bytes + b"\nendstream endobj\n",
        b"5 0 obj << /Type /Font /Subtype /Type1 /BaseFont /Helvetica >> endobj\n",
    ]

    out = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for obj in objects:
        offsets.append(len(out))
        out.extend(obj)
    xref_pos = len(out)
    out.extend(f"xref\n0 {len(offsets)}\n0000000000 65535 f \n".encode("ascii"))
    for off in offsets[1:]:
        out.extend(f"{off:010d} 00000 n \n".encode("ascii"))
    out.extend(
        f"trailer << /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode("ascii")
    )
    return bytes(out)


def test_samples_and_demo_trap_graph_analysis():
    with TestClient(app) as client:
        # 1. List built-in samples (route that doesn't touch DB)
        samples = client.get("/api/contracts/samples")
        assert samples.status_code == 200
        assert len(samples.json()) == 3

        # 2. Analyze the Rental Contract demo and check extracted financial terms + cross-clause trap graph
        analyzed = client.post("/api/contracts/analyze-text", json={"sample_id": "chirie_capcane_ro"})
        assert analyzed.status_code == 201
        body = analyzed.json()
        assert body["page_count"] == 3
        assert body["safety_score"] < 45
        assert body["financial_terms"]["monthly_amount_eur"] == 650.0
        assert body["financial_terms"]["deposit_eur"] == 1300.0
        assert len(body["clauses"]) >= 6

        # Must detect cross-clause traps (e.g. Art. 2 deposit forfeiture <-> Art. 5 unilateral termination)
        assert len(body["trap_edges"]) >= 1
        assert "↔" in body["trap_edges"][0]["title"]

        # 3. Verify SSE progress stream recorded all stages up to 100%
        sse = client.get(f"/api/contracts/{body['id']}/events")
        assert sse.status_code == 200
        assert '"percent": 100' in sse.text


def test_real_pdf_upload_and_delete():
    pdf_bytes = _build_minimal_pdf(
        [
            "CONTRACT TEST PDF",
            "Art. 1. Obiectul si tariful",
            "Tariful lunar este de 900 EUR pe luna pe o durata de 12 luni.",
            "Art. 2. Penalitati",
            "In caz de intarziere se aplica penalitati de 4% pe zi fara niciun plafon.",
            "Art. 3. Raspundere",
            "Prestatorul are raspundere nelimitata cu intregul patrimoniu.",
        ]
    )
    with TestClient(app) as client:
        upload = client.post(
            "/api/contracts/upload-pdf",
            files={"file": ("contract_furnizor.pdf", pdf_bytes, "application/pdf")},
            data={"contract_type": "freelance_b2b"},
        )
        assert upload.status_code == 201
        created = upload.json()
        assert created["title"] == "contract furnizor"
        assert created["financial_terms"]["monthly_amount_eur"] == 900.0
        assert len(created["trap_edges"]) >= 1  # excessive_penalty <-> unlimited_liability

        # List contracts -> 1 item
        listed = client.get("/api/contracts")
        assert len(listed.json()) == 1

        # Delete contract -> 204 No Content, then 404 on fetch
        deleted = client.delete(f"/api/contracts/{created['id']}")
        assert deleted.status_code == 204
        missing = client.get(f"/api/contracts/{created['id']}")
        assert missing.status_code == 404
