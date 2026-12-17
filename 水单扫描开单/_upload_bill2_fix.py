# -*- coding: utf-8 -*-
import json
import urllib.request
from pathlib import Path

BASE = Path(__file__).resolve().parent / "_figma_shots"
JOBS = [
    (
        "qa_jjf_bill2_v2.png",
        "https://mcp.figma.com/mcp/upload/290dd153-32ca-46a5-aa25-29fbb099c159/submit?scaleMode=FILL&currentPageId=0%3A1",
    ),
    (
        "qa_gms_bill2_v2.png",
        "https://mcp.figma.com/mcp/upload/2730f04b-32e1-496b-bf6d-b1796aece204/submit?scaleMode=FILL&currentPageId=0%3A1",
    ),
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
    for name, url in JOBS:
        r = upload(BASE / name, url)
        print(name, r.get("placedOnNodeId") or r)


if __name__ == "__main__":
    main()
