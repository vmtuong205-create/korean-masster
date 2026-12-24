"""Offline, additive recovery to a NEW already-initialized Lumi database.
Defaults to verify-only. Never restores sessions, OTP, session secret or audio
binaries. Never send the backup or its password to GitHub.
"""
import argparse
import getpass
import json
import os
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from operations import BACKUP_TABLES, MAX_BACKUP, decrypt_snapshot

def main():
    p=argparse.ArgumentParser()
    p.add_argument("file",type=Path)
    p.add_argument("--apply",action="store_true",help="Insert only missing records in a NEW initialized database")
    a=p.parse_args()
    if a.file.stat().st_size > MAX_BACKUP*2:
        p.error("Backup too large")
    doc=decrypt_snapshot(json.loads(a.file.read_text()),getpass.getpass("Backup passphrase: "))
    counts={t:len(doc["tables"][t]) for t in BACKUP_TABLES}
    print("Verified encrypted backup; record counts:",json.dumps(counts))
    if not a.apply:
        return
    import psycopg
    from psycopg import sql
    from psycopg.rows import dict_row
    url=os.environ.get("LUMI_RESTORE_DATABASE_URL")
    if not url or not os.environ.get("LUMI_RESTORE_CONFIRM_EMPTY")=="YES":
        p.error("Set LUMI_RESTORE_DATABASE_URL and LUMI_RESTORE_CONFIRM_EMPTY=YES for a new database only")
    with psycopg.connect(url,sslmode="require",row_factory=dict_row) as c:
        c.execute("SELECT pg_advisory_xact_lock(816203)")
        if c.execute("SELECT count(*) AS n FROM km_private.users").fetchone()["n"]:
            raise SystemExit("Restore refused: target already contains users.")
        c.execute("CREATE TABLE IF NOT EXISTS km_private.lm_history(uid TEXT PRIMARY KEY,payload TEXT NOT NULL)")
        # All statements run in one transaction; foreign key or schema failures roll back.
        for table in BACKUP_TABLES:
            columns={r["column_name"] for r in c.execute("SELECT column_name FROM information_schema.columns WHERE table_schema='km_private' AND table_name=%s",(table,))}
            for row in doc["tables"][table]:
                if not row or not set(row)<=columns:
                    raise ValueError("Backup/target schema mismatch: "+table)
                if table=="settings" and (row.get("key") not in ("learning_mode","ai_auto_publish") and not str(row.get("key","")).startswith("branding:")):
                    raise ValueError("Unexpected settings key")
                names=list(row)
                q=sql.SQL("INSERT INTO km_private.{} ({}) VALUES ({}) ON CONFLICT DO NOTHING").format(sql.Identifier(table),sql.SQL(",").join(map(sql.Identifier,names)),sql.SQL(",").join(sql.Placeholder()*len(names)))
                c.execute(q,[row[k] for k in names])
        print("Recovery transaction completed; existing initialized records preserved. Reconfigure secrets separately, rerun audio sync and verify.")
if __name__=="__main__":
    main()
