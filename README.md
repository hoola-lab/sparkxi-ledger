# SparkXI ledger — public lock chain / 公開存證鏈

**English.** Every big-five league match priced by SparkXI's backbone is locked 60 minutes before kick-off:
the market starting point (SBO, with Pinnacle as control) and two baseline models (Dixon-Coles, Elo) are written
as one canonical JSON line, hashed with SHA-256, and timestamped with OpenTimestamps before kick-off. Each UTC day
gets a manifest that embeds the SHA-256 of the previous day's manifest.

**繁中。** SparkXI 骨幹對五大聯賽每場比賽，在開賽前 60 分鐘把市場起點（SBO 為主、Pinnacle 對照）與兩個基準模型
（Dixon-Coles、Elo）寫成一行標準化 JSON，計 SHA-256，並在開賽前以 OpenTimestamps 存證。每個 UTC 日一份 manifest，
嵌入前一日 manifest 的 SHA-256。

## 新鏈起點 / Genesis
This chain starts at `genesis.json`. The earlier chain (`sparkxi-attest`) ended on **2026-09-03**; the two chains
are not linked. 本鏈由 `genesis.json` 起；舊鏈止於 **2026-09-03**，兩鏈不相連。

## 結構 / Layout
```
genesis.json
locks/YYYY-MM-DD/HHMM.jsonl(.ots)   one batch per kick-off time; one canonical JSON per line
manifests/YYYY-MM-DD.json(.ots)     {"chain","date","prev_sha256","batches","locks","created_utc"}
verify_chain.py                     stdlib-only checker
```
Canonical JSON = `json.dumps(obj, sort_keys=True, separators=(",",":"), ensure_ascii=False)`, UTF-8.
A lock's SHA-256 is computed over its line **without** the trailing newline.

## 驗證步驟 / How to verify
1. `git clone https://github.com/hoola-lab/sparkxi-ledger && cd sparkxi-ledger`
2. Hash chain, batch files and per-line hashes / 雜湊鏈、批次檔、逐行雜湊：
   `python3 verify_chain.py` → expect `✓ 通過`
3. Manual spot check of one day D / 人手抽查某日 D：
   - `sha256sum manifests/<D-1>.json` equals `prev_sha256` in `manifests/<D>.json`
     (for the first manifest: `sha256sum genesis.json`).
   - For any line L of a batch file: `printf '%s' "L" | sha256sum` appears in that day's `locks`.
4. OpenTimestamps / 時間戳：`pip install opentimestamps-client==0.8.0`, then
   `ots verify manifests/<D>.json.ots` and `ots verify locks/<D>/<HHMM>.jsonl.ots`
   (needs a local Bitcoin Core node; alternatively upload the `.ots` and the file to https://opentimestamps.org).
   A batch's timestamp earlier than the kick-off time proves the lock existed before the match started.

Baseline comparison only — not betting advice. 只作基準對照，不構成投注建議。
