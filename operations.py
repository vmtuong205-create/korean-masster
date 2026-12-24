"""Read-only maintenance checks and password-encrypted private data backups.
No provider API calls, no public learner data, no destructive recovery.
"""
import base64
import hashlib
import json
import os
import re
import unicodedata
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

VOICES = ("female", "male")
KINDS = {"words": 4, "grammar": 3, "phrases": 3}
MAX_BACKUP = 24_000_000
BACKUP_TABLES = (
    "users", "lessons", "progress", "settings", "premium_orders",
    "support_tickets", "lm_activity", "lm_preferences", "lm_reviews",
    "lm_coupons", "lm_coupon_redemptions", "lm_announcement", "lm_history",
    "lm_audio_public", "lm_audio_levels", "ai_quota", "daily_jobs",
)
SETTINGS_FILTER = "key IN ('learning_mode','ai_auto_publish') OR key LIKE 'branding:%'"
# No session tokens, OTP, reset secrets, session secret, or generated private audio.
# The public MP3 binaries already reside in the versioned audio_bank.
SCAN_LIMIT = 100_000


def public_key(text, voice):
    return hashlib.sha256((("public-Aoede-v1" if voice == "female" else "public-male-v1") + "\0" + text).encode()).hexdigest()


def audio_header(data, size):
    return 128 < size <= 4_000_000 and (data.startswith(b"ID3") or (len(data) > 1 and data[0] == 255 and data[1] & 224 == 224))


def bank_audit(root):
    """Count distinct mapped files, not level-manifest rows. No audio regeneration."""
    root = Path(root)
    rows = json.loads((root / "scripts/listening_audio.json").read_text(encoding="utf-8"))
    if not isinstance(rows, list) or len(rows) > 200_000:
        raise ValueError("Invalid manifest")
    by_key, triples, bad_rows, duplicates = {}, set(), 0, 0
    for row in rows:
        if not isinstance(row, dict):
            bad_rows += 1
            continue
        text, voice, level = row.get("text"), row.get("voice"), row.get("level")
        if (not isinstance(text, str) or not 1 <= len(text) <= 300 or
                not re.search("[가-힣]", text) or voice not in VOICES or
                type(level) is not int or not 1 <= level <= 6):
            bad_rows += 1
            continue
        triple = (text, voice, level)
        if triple in triples:
            duplicates += 1
        triples.add(triple)
        by_key[public_key(text, voice)] = voice
    bank = root / "audio_bank"
    names = {p.stem for p in bank.glob("*.mp3") if p.is_file()}
    missing = set(by_key) - names
    orphan = names - set(by_key)
    invalid = set()
    for k in names:
        path = bank / (k + ".mp3")
        try:
            if path.is_symlink():
                invalid.add(k)
                continue
            with path.open("rb") as f:
                head = f.read(3)
            if not audio_header(head, path.stat().st_size):
                invalid.add(k)
        except OSError:
            invalid.add(k)
    ready = set(by_key) & names - invalid
    # A recording can be shared by several levels; each level's denominator
    # is its distinct manifest texts, requiring both voices for each text.
    level_terms = {n: set() for n in range(1, 7)}
    for text, voice, level in triples:
        level_terms[level].add(text)
    by_level = {}
    for level, terms in level_terms.items():
        voice_stats = {v: dict(ready=0, missing=0, invalid=0) for v in VOICES}
        complete, problems = 0, []
        for term in sorted(terms):
            issues = {}
            for voice in VOICES:
                key = public_key(term, voice)
                # A global, valid mapped file is reusable across levels.
                state = "ready" if key in ready else "invalid" if key in invalid else "missing"
                voice_stats[voice][state] += 1
                if state != "ready":
                    issues[voice] = state
            if not issues:
                complete += 1
            elif len(problems) < 20:
                problems.append({"text": term, "voices": issues})
        by_level[str(level)] = {"terms": len(terms), "complete": complete,
                                "voices": voice_stats, "problems": problems}
    return {"manifest_rows": len(rows), "file_count": len(names),
            "ready": len(ready), "missing_manifest_files": len(missing),
            "orphan_files": len(orphan), "invalid_files": len(invalid),
            "invalid_rows": bad_rows, "duplicate_rows": duplicates,
            "voices": {v: sum(by_key[k] == v for k in ready) for v in VOICES},
            "by_level": by_level,
            "problem_keys": sorted(missing | invalid | orphan)[:30]}


def lesson_key(kind, term):
    term = unicodedata.normalize("NFKC", term).strip()
    if kind == "grammar":
        return re.sub(r"\s+", "", term.lstrip("-"))
    return " ".join(term.split())


def lesson_audit(rows):
    """Flag structural issues, incomplete examples and normalized duplicates.
    A human/independent language review is still needed to verify meanings.
    """
    seen = Counter()
    counts = Counter()
    examples = []
    for x in rows:
        counts["total"] += 1
        kind, term, level = x["kind"], x["term"], x["level"]
        counts["published" if x["approved"] else "pending"] += 1
        if kind not in KINDS or not isinstance(term, str) or not re.search("[가-힣]", term) or type(level) is not int or not 1 <= level <= 6:
            counts["invalid"] += 1
            continue
        k = (kind, lesson_key(kind, term))
        seen[k] += 1
        flags = []
        if seen[k] > 1:
            counts["duplicates"] += 1
            flags.append("duplicate")
        try:
            row = json.loads(x["payload"])
            if not isinstance(row, list) or len(row) != KINDS[kind] or any(not isinstance(v,str) or len(v)>500 for v in row):
                raise ValueError()
            if lesson_key(kind, row[0]) != k[1] or not row[1].strip():
                raise ValueError()
            if not any(ch.isalpha() and not ("가" <= ch <= "힣") for ch in row[1]):
                flags.append("meaning_review")
                counts["meaning_review"] += 1
            if kind == "words" and (not row[2].strip() or not row[3].strip()):
                flags.append("missing_example")
                counts["missing_example"] += 1
            elif kind == "grammar" and not row[2].strip():
                flags.append("missing_example")
                counts["missing_example"] += 1
            if kind in ("words","grammar") and row[2].strip() and not re.search("[가-힣]", row[2]):
                flags.append("example_review")
                counts["example_review"] += 1
        except (ValueError, TypeError, json.JSONDecodeError):
            counts["invalid"] += 1
            flags.append("invalid")
        if flags and len(examples) < 30:
            examples.append({"level": level, "kind": kind, "term": term[:100], "flags": flags})
    return {**{k: counts[k] for k in ("total","published","pending","duplicates","invalid","meaning_review","missing_example","example_review")},
            "unique_by_kind": {k: sum(t[0] == k for t in seen) for k in KINDS},
            "examples": examples}


def snapshot(conn):
    """Consistent bounded snapshot of durable application records (not credentials
    used for live sessions, secrets, or regenerable MP3 data). Caller sets
    REPEATABLE READ READ ONLY before invoking; never log or print contents."""
    data = {}
    size = 0
    for table in BACKUP_TABLES:
        if not conn.execute("SELECT to_regclass(%s) AS name", ("km_private."+table,)).fetchone()["name"]:
            if table != "lm_history":
                raise ValueError("Required backup table missing")
            data[table] = []
            continue
        if table == "lm_audio_public":
            query = "SELECT row_to_json(t)::text AS row FROM (SELECT cache_key,text FROM km_private.lm_audio_public) t"
        elif table == "settings":
            query = "SELECT row_to_json(t)::text AS row FROM (SELECT key,value FROM km_private.settings WHERE "+SETTINGS_FILTER+") t"
        else:
            query = "SELECT row_to_json(t)::text AS row FROM km_private."+table+" t"
        records = []
        # Server-side cursor prevents the full unbounded result being buffered.
        with conn.cursor(name="lumi_backup_"+table) as cur:
            cur.execute(query)
            for item in cur:
                size += len(item["row"].encode("utf-8"))+2
                if size > MAX_BACKUP or len(records) >= SCAN_LIMIT:
                    raise ValueError("Backup exceeds safe export size")
                records.append(json.loads(item["row"]))
        data[table] = records
    return {"format":"lumi-private-v1","created":datetime.now(timezone.utc).isoformat(),"tables":data}


def _key(passphrase, salt):
    if not isinstance(passphrase, str) or not 16 <= len(passphrase) <= 128:
        raise ValueError("Backup passphrase must contain 16–128 characters")
    return hashlib.pbkdf2_hmac("sha256", passphrase.encode("utf-8"), salt, 600_000, 32)


def encrypt_snapshot(data, passphrase):
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    raw = json.dumps(data, ensure_ascii=False, separators=(",",":")).encode()
    if len(raw) > MAX_BACKUP:
        raise ValueError("Backup too large")
    salt, nonce = os.urandom(16), os.urandom(12)
    encrypted = AESGCM(_key(passphrase,salt)).encrypt(nonce, raw, b"lumi-private-v1")
    return {"format":"lumi-private-v1","kdf":"PBKDF2-HMAC-SHA256-600000",
            "salt":base64.b64encode(salt).decode(),"nonce":base64.b64encode(nonce).decode(),
            "ciphertext":base64.b64encode(encrypted).decode()}


def decrypt_snapshot(envelope, passphrase):
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    if envelope.get("format") != "lumi-private-v1" or envelope.get("kdf") != "PBKDF2-HMAC-SHA256-600000":
        raise ValueError("Unsupported backup")
    salt, nonce, cipher = [base64.b64decode(envelope[k],validate=True) for k in ("salt","nonce","ciphertext")]
    if len(salt)!=16 or len(nonce)!=12 or len(cipher)>MAX_BACKUP+16:
        raise ValueError("Invalid backup")
    raw = AESGCM(_key(passphrase,salt)).decrypt(nonce,cipher,b"lumi-private-v1")
    data = json.loads(raw)
    if data.get("format") != "lumi-private-v1" or set(data.get("tables",{})) != set(BACKUP_TABLES):
        raise ValueError("Invalid backup tables")
    if any(not isinstance(rows,list) or len(rows)>SCAN_LIMIT or any(not isinstance(r,dict) for r in rows) for rows in data["tables"].values()):
        raise ValueError("Invalid backup rows")
    return data
