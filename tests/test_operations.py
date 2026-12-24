import json
import tempfile
import unittest
from pathlib import Path
from operations import bank_audit, public_key, lesson_audit, BACKUP_TABLES, encrypt_snapshot, decrypt_snapshot

class MaintenanceTests(unittest.TestCase):
    def test_audio_distinct_voices_missing_bad_orphan_duplicates(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);(root/'scripts').mkdir();(root/'audio_bank').mkdir()
            rows=[dict(text='학교',voice='female',level=1),dict(text='학교',voice='female',level=2),dict(text='학교',voice='male',level=1),dict(text='책',voice='male',level=1)]
            rows.append(rows[0].copy());rows.append(dict(text='invalid',voice='female',level=2))
            (root/'scripts/listening_audio.json').write_text(json.dumps(rows))
            (root/'audio_bank'/f"{public_key('학교','female')}.mp3").write_bytes(b'ID3'+b'x'*200)
            (root/'audio_bank'/f"{public_key('학교','male')}.mp3").write_bytes(b'bad')
            (root/'audio_bank'/'orphan.mp3').write_bytes(b'ID3'+b'x'*200)
            d=bank_audit(root)
            self.assertEqual((d['ready'],d['voices']['female'],d['voices']['male']), (1,1,0))
            self.assertEqual((d['missing_manifest_files'],d['invalid_files'],d['orphan_files'],d['duplicate_rows'],d['invalid_rows']), (1,1,1,1,1))
            self.assertEqual(d['by_level']['1']['terms'],2)
            self.assertEqual(d['by_level']['1']['complete'],0)
            self.assertEqual(d['by_level']['1']['voices']['male'],dict(ready=0,missing=1,invalid=1))
            self.assertEqual(d['by_level']['1']['voices']['female'],dict(ready=1,missing=1,invalid=0))
            self.assertEqual(d['by_level']['2']['voices']['female']['ready'],1)
            self.assertEqual(d['by_level']['2']['voices']['male']['invalid'],1)
            self.assertEqual(d['by_level']['6']['terms'],0)
    def test_lesson_review_flags(self):
        rows=[dict(level=1,kind='words',term='학교',payload=json.dumps(['학교','trường','','']),approved=True),
              dict(level=2,kind='words',term='학교 ',payload=json.dumps(['학교 ','trường','학교에 가요.','Tôi đi học.']),approved=False),
              dict(level=2,kind='words',term='책',payload='broken',approved=True),
              dict(level=3,kind='grammar',term='-기',payload=json.dumps(['-기','danh từ hóa','읽기 쉬워요.']),approved=True)]
        d=lesson_audit(rows)
        self.assertEqual((d['total'],d['published'],d['pending'],d['duplicates'],d['missing_example'],d['invalid']), (4,3,1,1,1,1))
        self.assertEqual(d['unique_by_kind']['words'],2)
    def test_encryption_tamper_and_wrong_password(self):
        from cryptography.exceptions import InvalidTag
        from base64 import b64decode,b64encode
        data={'format':'lumi-private-v1','tables':{t:[] for t in BACKUP_TABLES}}
        data['tables']['users']=[{'email':'local-test@example.invalid','password':'dummy hash'}]
        password='a test backup passphrase!'
        env=encrypt_snapshot(data,password)
        self.assertNotIn('example.invalid',json.dumps(env))
        self.assertEqual(decrypt_snapshot(env,password),data)
        with self.assertRaises(InvalidTag):decrypt_snapshot(env,'wrong test passphrase!')
        b=bytearray(b64decode(env['ciphertext']));b[0]^=1;env['ciphertext']=b64encode(b).decode()
        with self.assertRaises(InvalidTag):decrypt_snapshot(env,password)
if __name__=='__main__':unittest.main()
