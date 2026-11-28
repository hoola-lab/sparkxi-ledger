#!/usr/bin/env python3
"""SparkXI 存證鏈核對（只用 Python 標準庫）。在 ledger repo 根目錄執行：python3 verify_chain.py

核對：1 第一份 manifest 的 prev_sha256 = sha256(genesis.json)；2 每份 manifest 的 prev_sha256 = 前一日 manifest 檔案的
sha256，日期連續；3 每個批次檔的 sha256 與 manifest 所記相同；4 批次檔逐行（不含換行）的 sha256 與 manifest 的 locks 相同。
OpenTimestamps 另以 `ots verify <檔案>.ots` 核對（見 README）。
"""
import glob
import hashlib
import json
import os
import sys
from datetime import date, timedelta


def sha(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def main(root="."):
    errs = []
    prev_sha, prev_day = sha(os.path.join(root, "genesis.json")), None
    files = sorted(glob.glob(os.path.join(root, "manifests", "*.json")))
    for path in files:
        m = json.load(open(path, encoding="utf-8"))
        day = date.fromisoformat(m["date"])
        if prev_day and day != prev_day + timedelta(days=1):
            errs.append(f"{m['date']}：日期不連續（上一份 {prev_day}）")
        if m["prev_sha256"] != prev_sha:
            errs.append(f"{m['date']}：prev_sha256 不符")
        listed = {l["sha256"] for l in m["locks"]}
        seen = set()
        for b in m["batches"]:
            bp = os.path.join(root, b["file"])
            if sha(bp) != b["sha256"]:
                errs.append(f"{m['date']}：批次檔 {b['file']} 的 sha256 不符")
            for line in open(bp, encoding="utf-8").read().splitlines():
                seen.add(hashlib.sha256(line.encode("utf-8")).hexdigest())
        if seen != listed:
            errs.append(f"{m['date']}：批次檔逐行雜湊與 locks 不符")
        prev_sha, prev_day = sha(path), day
    for e in errs:
        print("✗", e)
    print(f"{'✓ 通過' if not errs else '✗ 失敗'}：manifest {len(files)} 份")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "."))
