import os
import unittest
import uuid
from datetime import timedelta

# This suite must only run against a disposable CI database.
if os.environ.get("LUMORA_TEST_DATABASE") != "1":
    raise RuntimeError("Refusing to run against a non-test database")

from server import app, db, token_hash

class BetaSmoke(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()
        self.base = "https://localhost"
        self.username = "test_" + uuid.uuid4().hex[:12]
        self.password = "Test-only-Password-2026!"
        self.assertEqual(self.post("/api/register", {"username":self.username,"email":self.username+"@example.invalid","name":"Beta test","password":self.password}).status_code,200)

    def post(self, path, data):
        return self.client.post(path,json=data,base_url=self.base)

    def get(self, path):
        return self.client.get(path,base_url=self.base)

    def login(self, mode):
        return self.post("/api/login",{"username":self.username,"password":self.password,"client_mode":mode})

    def age(self):
        with self.client.session_transaction(base_url=self.base) as session:
            token = token_hash(session["sid"])
        with db() as c:
            c.execute("UPDATE auth_sessions SET last_seen=CURRENT_TIMESTAMP - make_interval(mins => 6) WHERE token=?",(token,))

    def test_web_expires(self):
        self.assertEqual(self.login("web").status_code,200)
        self.age()
        self.assertIsNone(self.get("/api/me").json["user"])
        self.assertEqual(self.post("/api/session/heartbeat",{}).status_code,401)

    def test_app_retains_then_logs_out(self):
        self.assertEqual(self.login("app").status_code,200)
        self.age()
        self.assertIsNotNone(self.get("/api/me").json["user"])
        self.assertEqual(self.post("/api/session/heartbeat",{}).status_code,200)
        self.assertEqual(self.post("/api/logout",{}).status_code,200)
        self.assertIsNone(self.get("/api/me").json["user"])

    def test_admin_app_retains_and_requires_password(self):
        with db() as c:
            c.execute("UPDATE users SET role='admin' WHERE username=?",(self.username,))
        self.assertEqual(self.login("app").status_code,200)
        self.age()
        self.assertEqual(self.get("/api/me").json["user"]["role"],"admin")
        self.assertEqual(self.post("/api/session/heartbeat",{}).status_code,200)
        self.assertEqual(self.post("/api/admin/auto-publish",{"enabled":True}).status_code,428)
        self.assertEqual(self.post("/api/admin/auto-publish",{"enabled":True,"_admin_password":"wrong"}).status_code,428)
        self.assertEqual(self.post("/api/admin/auto-publish",{"enabled":True,"_admin_password":self.password}).status_code,200)
        self.assertEqual(self.post("/api/logout",{}).status_code,200)
        self.assertIsNone(self.get("/api/me").json["user"])

    def test_admin_web_expires(self):
        with db() as c:
            c.execute("UPDATE users SET role='admin' WHERE username=?",(self.username,))
        self.assertEqual(self.login("web").status_code,200)
        self.age()
        self.assertIsNone(self.get("/api/me").json["user"])

    def test_wrong_password(self):
        self.assertEqual(self.post("/api/login",{"username":self.username,"password":"wrong"}).status_code,401)

    def test_admin_denied(self):
        self.assertEqual(self.login("web").status_code,200)
        self.assertEqual(self.get("/api/admin/users").status_code,403)
        self.assertEqual(self.post("/api/admin/approve",{"level":1,"kind":"phrases","term":"안녕하세요"}).status_code,403)

    def test_maintenance_permissions_and_encrypted_export(self):
        self.assertEqual(self.get("/api/admin/maintenance").status_code,403)
        self.assertEqual(self.login("web").status_code,200)
        self.assertEqual(self.get("/api/admin/maintenance").status_code,403)
        self.assertEqual(self.post("/api/admin/private-backup",{"_admin_password":self.password,"passphrase":"Independent test passphrase!"}).status_code,403)
        with db() as c:
            c.execute("UPDATE users SET role='admin' WHERE username=?",(self.username,))
        self.assertEqual(self.login("web").status_code,200)
        d=self.get("/api/admin/maintenance")
        self.assertEqual(d.status_code,200,d.json)
        self.assertIn("quality",d.json)
        self.assertIn("quotas",d.json)
        self.assertEqual(set(d.json["files"]["by_level"]),set("123456"))
        self.assertEqual(d.json["checks"]["database_read"],"ok")
        self.assertEqual(d.json["build"],self.get("/api/app-version").json["version"])
        phrase="Independent test passphrase!"
        self.assertEqual(self.post("/api/admin/private-backup",{"_admin_password":"wrong","passphrase":phrase}).status_code,403)
        result=self.post("/api/admin/private-backup",{"_admin_password":self.password,"passphrase":phrase})
        self.assertEqual(result.status_code,200,result.json)
        from operations import decrypt_snapshot
        private=decrypt_snapshot(result.json["backup"],phrase)
        self.assertTrue(any(u["username"]==self.username for u in private["tables"]["users"]))
        self.assertNotIn("auth_sessions",private["tables"])
        self.assertNotIn("session_secret",[s["key"] for s in private["tables"]["settings"]])
        self.assertNotIn("audio",private["tables"]["lm_audio_public"][0] if private["tables"]["lm_audio_public"] else {})
        self.assertEqual(self.post("/api/admin/daily",{"slot":0}).status_code,503)

    def test_public_pages(self):
        for path in ("/","/api/app-version","/api/library","/api/ai/status","/manifest.webmanifest"):
            self.assertEqual(self.get(path).status_code,200,path)

    def test_progress(self):
        self.assertEqual(self.login("web").status_code,200)
        self.assertEqual(self.post("/api/progress",{"known":["학교"]}).status_code,200)
        self.assertIn("학교",self.get("/api/progress").json["known"])

if __name__ == "__main__":
    unittest.main()
