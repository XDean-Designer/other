# -*- coding: utf-8 -*-
import json
import urllib.request
from pathlib import Path

BASE = Path(__file__).resolve().parent / "_figma_shots"
JOBS = [
    ("gms_02_cam.png", "https://mcp.figma.com/mcp/upload/d465c6a9-7704-46fb-8153-4a39336c88dd/submit?scaleMode=FILL&currentPageId=0%3A1"),
    ("gms_05_recog.png", "https://mcp.figma.com/mcp/upload/96f15e6c-ad11-4659-9707-28a70f52e00e/submit?scaleMode=FILL&currentPageId=0%3A1"),
    ("gms_06_confirm.png", "https://mcp.figma.com/mcp/upload/fbe2f05d-d5da-419f-95ee-3039a3498345/submit?scaleMode=FILL&currentPageId=0%3A1"),
    ("gms_07_station_dlg.png", "https://mcp.figma.com/mcp/upload/3444b795-b0f7-4ee3-8f77-ecba57488301/submit?scaleMode=FILL&currentPageId=0%3A1"),
    ("gms_11_bill2.png", "https://mcp.figma.com/mcp/upload/b87d05c7-900c-4bcd-b4cd-2d151c272590/submit?scaleMode=FILL&currentPageId=0%3A1"),
    ("11_bill2.png", "https://mcp.figma.com/mcp/upload/9f551e4d-b18e-4168-bc1c-f23e82844b5b/submit?scaleMode=FILL&currentPageId=0%3A1"),
    ("07_station_dlg.png", "https://mcp.figma.com/mcp/upload/68055725-7891-4bd4-b385-3438dbbb07fb/submit?scaleMode=FILL&currentPageId=0%3A1"),
]


def upload(path: Path, url: str) -> dict:
    boundary = "----CursorBoundary7f3a"
    data = path.read_bytes()
    body = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="file"; filename="{path.name}"\r\n'
        f"Content-Type: image/png\r\n\r\n"
    ).encode() + data + f"\r\n--{boundary}--\r\n".encode()
    req = urllib.request.Request(
        url,
        data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        return json.loads(resp.read().decode())


def main() -> None:
    results = []
    for name, url in JOBS:
        r = upload(BASE / name, url)
        print(name, r.get("nodeId") or r.get("placedNodeId") or r)
        results.append({"file": name, **r})
    (BASE / "upload_results_gms.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8"
    )


if __name__ == "__main__":
    main()
