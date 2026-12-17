"""Collaudo di claude-bridge-skill: punto di scambio su cartella, blocchi delle funzioni
dell'app, ambiente via file, provenienza del motore.

Esecuzione (dalla radice della skill):  python -m unittest discover -s tests -v
Sola libreria standard. Due «PC» simulati con cartelle utente separate e una cartella
condivisa nella stessa cartella temporanea.
"""

from __future__ import annotations

import contextlib
import hashlib
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import cbs  # noqa: E402
import cbs_cartella as hub  # noqa: E402
from cbridge.common import CBError  # noqa: E402
from cbridge.config import Config, new_secret  # noqa: E402
from cbridge.paths import encode_project_dir  # noqa: E402

SID = "11111111-2222-3333-4444-555555555555"


class PC:
    def __init__(self, base: Path, name: str) -> None:
        self.name = name
        self.user = base / name / "home"
        self.cbhome = self.user / ".claude-bridge"
        self.user.mkdir(parents=True)
        cfg = Config.load(self.cbhome, must_exist=False)
        cfg.data["machine"] = name
        cfg.data["secret"] = new_secret()
        cfg.data["claude"]["user_home"] = str(self.user)
        cfg.data["sync"]["keep_versions"] = 2
        cfg.save()

    @property
    def cfg(self) -> Config:
        return Config.load(self.cbhome)

    def run(self, *argv: str) -> tuple:
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = cbs.main(["--home", str(self.cbhome)] + list(argv))
        return code, out.getvalue(), err.getvalue()


def make_project(pc: PC, rel: str) -> Path:
    root = pc.user / rel
    (root / "src").mkdir(parents=True)
    (root / "src" / "main.py").write_text("print('ciao')\n", encoding="utf-8")
    (root / "CLAUDE.md").write_text(f"# Regole\nRadice: {root}\n", encoding="utf-8")
    (root / "data.bin").write_bytes(os.urandom(200 * 1024 + 17))
    hist = pc.user / ".claude" / "projects" / encode_project_dir(str(root))
    (hist / "memory").mkdir(parents=True)
    lines = [{"cwd": str(root), "sessionId": SID, "type": "user"},
             {"cwd": str(root / "src"), "message": f"letto {root / 'src' / 'main.py'}"}]
    (hist / f"{SID}.jsonl").write_text("".join(json.dumps(x) + "\n" for x in lines),
                                       encoding="utf-8")
    (hist / "memory" / "MEMORY.md").write_text("- preferenza: italiano\n", encoding="utf-8")
    (pc.user / ".claude.json").write_text(json.dumps({
        "projects": {str(root): {"allowedTools": ["Bash(ls:*)"],
                                 "hasTrustDialogAccepted": True}}}), encoding="utf-8")
    return root


class Base(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="cbs-test-"))
        self.shared = self.tmp / "condivisa"
        self.shared.mkdir()
        self.a = PC(self.tmp, "PCA")
        self.b = PC(self.tmp, "PCB")

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def pair(self) -> str:
        code, out, err = self.a.run("cartella", "crea", "--cartella", str(self.shared),
                                    "--nome", "hub")
        self.assertEqual(code, 0, err)
        hubcode = [ln.strip() for ln in out.splitlines() if ln.strip().startswith("CBH1-")][0]
        code, out, err = self.b.run("cartella", "abbina", "--cartella", str(self.shared),
                                    "--codice", hubcode)
        self.assertEqual(code, 0, err)
        return hubcode


class TestCodice(unittest.TestCase):
    def test_roundtrip(self) -> None:
        s = os.urandom(32)
        self.assertEqual(hub.decode_code(hub.encode_code(s)), s)

    def test_prefisso(self) -> None:
        with self.assertRaises(CBError):
            hub.decode_code("XYZ-AAAA")


class TestCartella(Base):
    def test_codice_errato(self) -> None:
        self.a.run("cartella", "crea", "--cartella", str(self.shared), "--nome", "hub")
        bad = hub.encode_code(os.urandom(32))
        code, _out, err = self.b.run("cartella", "abbina", "--cartella", str(self.shared),
                                     "--codice", bad)
        self.assertEqual(code, 2)
        self.assertIn("codice errato", err)

    def test_segreto_non_nella_cartella(self) -> None:
        hubcode = self.pair()
        secret = hub.decode_code(hubcode)
        for p in self.shared.rglob("*"):
            if p.is_file():
                data = p.read_bytes()
                self.assertNotIn(secret, data)
                self.assertNotIn(hubcode.encode(), data)

    def test_trasferimento_e_sync_bidirezionale(self) -> None:
        self.pair()
        ra = make_project(self.a, "lavori/progetto-x")
        code, _o, err = self.a.run("project", "add", "px", str(ra))
        self.assertEqual(code, 0, err)
        code, out, err = self.a.run("push-project", "px", "--to", "hub", "--no-reserve",
                                    "--no-progress")
        self.assertEqual(code, 0, err + out)
        rb = self.b.user / "altrove" / "progetto-x"
        code, out, err = self.b.run("pull-project", "px", "--peer", "hub", "--path", str(rb),
                                    "--no-reserve", "--no-progress")
        self.assertEqual(code, 0, err + out)
        # file identici, percorsi rimappati
        self.assertEqual((rb / "data.bin").read_bytes(), (ra / "data.bin").read_bytes())
        self.assertIn(str(rb), (rb / "CLAUDE.md").read_text(encoding="utf-8"))
        hist_b = self.b.user / ".claude" / "projects" / encode_project_dir(str(rb))
        self.assertTrue((hist_b / f"{SID}.jsonl").exists())
        self.assertIn(json.dumps(str(rb))[1:-1],
                      (hist_b / f"{SID}.jsonl").read_text(encoding="utf-8"))
        self.assertTrue((hist_b / "memory" / "MEMORY.md").exists())
        cj = json.loads((self.b.user / ".claude.json").read_text(encoding="utf-8"))
        self.assertTrue(str(rb) in cj["projects"] or rb.as_posix() in cj["projects"])
        # modifica su B, arriva su A
        (rb / "src" / "nuovo.py").write_text("x = 1\n", encoding="utf-8")
        code, out, err = self.b.run("sync", "--peer", "hub", "--no-progress")
        self.assertEqual(code, 0, err + out)
        code, out, err = self.a.run("sync", "--peer", "hub", "--no-progress")
        self.assertEqual(code, 0, err + out)
        self.assertEqual((ra / "src" / "nuovo.py").read_text(encoding="utf-8"), "x = 1\n")
        # cancellazione su A, arriva su B (nel cestino di B, non persa)
        (ra / "src" / "main.py").unlink()
        self.a.run("sync", "--peer", "hub", "--no-progress")
        self.b.run("sync", "--peer", "hub", "--no-progress")
        self.assertFalse((rb / "src" / "main.py").exists())
        # stato e verifica
        code, out, _e = self.a.run("cartella", "stato")
        self.assertEqual(code, 0)
        self.assertIn("px:", out)

    def test_conflitto_senza_perdite(self) -> None:
        self.pair()
        ra = make_project(self.a, "p")
        self.a.run("project", "add", "pc", str(ra))
        self.a.run("push-project", "pc", "--to", "hub", "--no-reserve", "--no-progress")
        rb = self.b.user / "p"
        self.b.run("pull-project", "pc", "--peer", "hub", "--path", str(rb), "--no-reserve",
                   "--no-progress")
        (ra / "data.bin").write_bytes(b"versione A" * 100)
        (rb / "data.bin").write_bytes(b"versione B" * 100)
        self.a.run("sync", "--peer", "hub", "--no-progress")
        self.b.run("sync", "--peer", "hub", "--no-progress")
        self.a.run("sync", "--peer", "hub", "--no-progress")
        for root in (ra, rb):
            copies = sorted(p.name for p in root.glob("data.conflict-*"))
            bodies = {(root / "data.bin").read_bytes()} | {(root / c).read_bytes()
                                                          for c in copies}
            self.assertEqual(bodies, {b"versione A" * 100, b"versione B" * 100}, root)

    def test_scritture_concorrenti_nei_registri(self) -> None:
        """Due PC scrivono lo stesso file partendo dalla stessa versione prima di vedersi:
        la piega produce la stessa copia di conflitto su entrambi."""
        self.pair()
        ca, cb = self.a.cfg, self.b.cfg
        fa = hub.FolderRemote.from_config(ca, "hub")
        fb = hub.FolderRemote.from_config(cb, "hub")
        fa.create_project("q", "q", {"files": True})
        fa.manifest("q")
        fb.manifest("q")  # entrambi vedono la cartella prima della scrittura dell'altro
        for fr, body in ((fa, b"uno"), (fb, b"due")):
            sha = hashlib.sha256(body).hexdigest()
            fr.put("q", "f/a.txt", io.BytesIO(body), len(body), sha, None, None)
        ma = fa.manifest("q")["items"]
        mb = fb.manifest("q")["items"]
        self.assertEqual(ma, mb)
        self.assertEqual(len(ma), 2)
        self.assertTrue(any(".conflict-" in k for k in ma))

    def test_firma_alterata_ignorata(self) -> None:
        self.pair()
        fa = hub.FolderRemote.from_config(self.a.cfg, "hub")
        fa.create_project("r", "r", {"files": True})
        body = b"contenuto"
        sha = hashlib.sha256(body).hexdigest()
        fa.manifest("r")
        fa.put("r", "f/x.txt", io.BytesIO(body), len(body), sha, None, None)
        log = next((fa._pdir("r") / "log").glob("*.jsonl"))
        line = json.loads(log.read_text(encoding="utf-8").splitlines()[0])
        line["k"] = "f/altro.txt"
        log.write_text(json.dumps(line) + "\n", encoding="utf-8")
        f = hub.fold_project(fa._pdir("r"), fa.secret)
        self.assertEqual(f.items, {})
        self.assertEqual(f.bad, 1)

    def test_ambiente_tramite_cartella(self) -> None:
        self.pair()
        code, out, err = self.a.run("cartella", "ambiente", "--peer", "hub")
        self.assertEqual(code, 0, err)
        self.assertIn("senza i segreti", out)
        code, out, err = self.b.run("env", "check", "--peer", "hub")
        self.assertIn(code, (0, 1), err)


class TestSkill(Base):
    def test_funzioni_app_bloccate(self) -> None:
        for argv in (["gui"], ["tray"], ["service", "install"], ["comandi", "install"],
                     ["mcp", "install"], ["update", "x.exe"]):
            code, _o, err = self.a.run(*argv)
            self.assertEqual(code, 4, argv)
            self.assertIn("richiede l'app", err)

    def test_comandi_consentiti(self) -> None:
        code, out, _e = self.a.run("funzioni")
        self.assertEqual(code, 0)
        self.assertIn("Richiede l'app", out)
        code, out, _e = self.a.run("versione")
        self.assertIn("4.0.0", out)

    def test_ambiente_via_file(self) -> None:
        f = self.tmp / "amb.json"
        code, _o, err = self.a.run("ambiente", "esporta", "--file", str(f))
        self.assertEqual(code, 0, err)
        code, out, err = self.b.run("ambiente", "confronta", "--file", str(f))
        self.assertIn(code, (0, 1), err)
        code, out, err = self.b.run("ambiente", "applica", "--file", str(f), "--preview")
        self.assertEqual(code, 0, err)
        self.assertIn("Allineamento della configurazione", out)
        data = json.loads(f.read_text(encoding="utf-8"))
        data["body"]["machine"] = "manomesso"
        f.write_text(json.dumps(data), encoding="utf-8")
        code, _o, err = self.b.run("ambiente", "confronta", "--file", str(f))
        self.assertEqual(code, 2)
        self.assertIn("impronta", err)

    def test_provenienza_motore(self) -> None:
        prov = json.loads((ROOT / "scripts" / "motore" / "PROVENIENZA.json")
                          .read_text(encoding="utf-8"))
        for rel, sha in prov["file"].items():
            p = ROOT / "scripts" / "motore" / rel
            self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(), sha, rel)


if __name__ == "__main__":
    unittest.main()
