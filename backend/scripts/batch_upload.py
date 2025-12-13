#!/usr/bin/env python3
"""批量上傳小說/素材的 CLI，透過 HTTP API 逐檔排入伺服器任務。"""

import argparse
import json
import os
from pathlib import Path
from typing import Dict, Optional

import requests


def authenticate(base_url: str, username: str, password: str) -> str:
    token_url = f"{base_url}/api/auth/token"
    response = requests.post(token_url, data={"username": username, "password": password}, timeout=30)
    response.raise_for_status()
    data = response.json()
    return data["access_token"]


def create_job(base_url: str, token: str, job_type: str, target_options: Optional[Dict]) -> int:
    url = f"{base_url}/api/batch-jobs"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"job_type": job_type, "target_options": target_options}
    response = requests.post(url, json=payload, headers=headers, timeout=30)
    response.raise_for_status()
    return response.json()["id"]


def upload_item(base_url: str, token: str, job_id: int, file_path: Path) -> None:
    url = f"{base_url}/api/batch-jobs/{job_id}/items"
    headers = {"Authorization": f"Bearer {token}"}
    with file_path.open("rb") as handle:
        files = {"file": (file_path.name, handle, "application/octet-stream")}
        response = requests.post(url, headers=headers, files=files, timeout=60)
    response.raise_for_status()


def main():
    parser = argparse.ArgumentParser(description="批量上傳小說或素材")
    parser.add_argument("path", type=Path, help="資料夾路徑")
    parser.add_argument("job_type", choices=["novel", "material"], help="任務類型")
    parser.add_argument("--base-url", default="http://127.0.0.1:8000", help="後端 API base url")
    parser.add_argument("--token", help="API Token（可透過 --username/--password 自動取得）")
    parser.add_argument("--username")
    parser.add_argument("--password")
    parser.add_argument("--options", help="JSON 字串或檔案路徑，作為 target_options")
    args = parser.parse_args()

    if not args.path.exists() or not args.path.is_dir():
        raise SystemExit("指定的資料夾不存在")

    token = args.token
    if not token:
        if not args.username or not args.password:
            raise SystemExit("需提供 --token 或帳號密碼")
        token = authenticate(args.base_url, args.username, args.password)

    options: Optional[Dict] = None
    if args.options:
        if Path(args.options).exists():
            options = json.loads(Path(args.options).read_text())
        else:
            options = json.loads(args.options)

    job_id = create_job(args.base_url, token, args.job_type, options)
    print(f"建立任務 #{job_id}")

    files = sorted([p for p in args.path.rglob('*') if p.is_file()])
    total = len(files)
    for idx, file_path in enumerate(files, start=1):
        try:
            upload_item(args.base_url, token, job_id, file_path)
            print(f"[{idx}/{total}] 已加入 {file_path.name}")
        except Exception as exc:  # pragma: no cover - CLI 例外提示
            print(f"[{idx}/{total}] 加入失敗 {file_path.name}: {exc}")

    print(f"任務 #{job_id} 已送出，請至 /api/batch-jobs/{job_id} 或前端介面查看進度")

if __name__ == "__main__":
    main()
