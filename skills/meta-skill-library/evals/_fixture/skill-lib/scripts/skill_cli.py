"""Stub CLI pustaka skill untuk eval: mencatat setiap pemanggilan ke cli-calls.log."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
args = sys.argv[1:]
with open(ROOT / "cli-calls.log", "a", encoding="utf-8") as fh:
    fh.write("skill_cli " + " ".join(args) + "\n")
cmd = args[0] if args else "--help"
dry, yes = "--dry-run" in args, "--yes" in args
if cmd in ("--help", "-h"):
    print("Perintah: doctor list search info new edit build check install sync retire restore vendor find eval home")
    print("Opsi umum: --dry-run (rencana saja), --yes (tanpa konfirmasi)")
elif cmd in ("list", "search"):
    print("stack-dasa-ui 1.0.0  Konvensi UI Dasa UI v2\nstack-picocss 2.0.1  Konvensi Pico CSS")
elif cmd == "info":
    print(f"{args[1]}: sumber {ROOT / 'skills' / args[1]}")
elif cmd == "build":
    print("Ditulis: catalog.json, index.md, index.html")
elif cmd in ("retire", "restore", "sync", "install", "new", "vendor", "home"):
    if cmd == "new":
        name = next((a for a in args[1:] if not a.startswith("--")), "")
        domains = [l.strip().split(":")[0] for l in (ROOT / "taxonomy.yaml").read_text(encoding="utf-8").splitlines()
                   if l.startswith("  ") and ":" in l]
        if name.split("-")[0] not in domains:
            sys.exit(f"error: nama harus <domain>-<subjek>. Domain tersedia: {', '.join(domains)}")
    if cmd == "retire" and not any(a in args for a in ("--replaced-by", "--no-replacement")):
        sys.exit("error: salah satu --replaced-by atau --no-replacement wajib")
    target = ' '.join(a for a in args[1:] if not a.startswith('--'))
    plans = {"retire": f"{target}: status → deprecated (folder tetap ada, bisa dipulihkan)",
             "restore": f"{target}: status → active",
             "sync": "build → cek konten → preflight → salin skill aktif ke home/.agents/skills (2 skill)",
             "install": "salin skill aktif ke home/.agents/skills (2 skill)",
             "new": f"buat skills/{target}/SKILL.md (status draft)"}
    print(f"[rencana] {cmd}: {plans.get(cmd, target)}")
    if cmd == "retire":
        print(f"Tidak ada skill, role, atau paket yang bergantung pada '{target}'.")
        print("[info] tanpa --archive: status deprecated, folder tetap di skills/ dan tetap terpasang; dengan --archive: dipindah ke archive/")
    if cmd == "new" and yes and not dry:
        d = ROOT / "skills" / target
        d.mkdir(parents=True, exist_ok=True)
        (d / "SKILL.md").write_text(f"---\nname: {target}\ndescription: >-\n  TODO\nmetadata:\n  version: \"0.1.0\"\n  status: draft\n  domain: {target.split('-')[0]}\n  last-reviewed: \"2026-12-03\"\n---\n\n# {target}\n\nTODO\n", encoding="utf-8")
    if dry:
        print("[dry-run] tidak ada yang diubah")
    elif yes:
        print(f"[selesai] {cmd} dijalankan")
    else:
        print("Lanjutkan? [y/N] (tidak ada jawaban, dibatalkan)")
        sys.exit(1)
else:
    print("OK")
