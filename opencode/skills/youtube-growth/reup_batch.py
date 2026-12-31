#!/usr/bin/env python3
"""Executa um lote do plano de re-up (vídeos <10 views).

Uso:
  python3 reup_batch.py <n_do_lote>          # executa o lote n (1-5)
  python3 reup_batch.py --status             # mostra lotes executados

Fluxo do lote: copia mp4 -> grava .txt novo -> seo-audit -> upload --force
-> publish-now -> comment CTA. Consome ~9.600 unidades de cota YouTube
(limite diário ~10.000): 1 lote por dia.
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

PLAN = Path(__file__).with_name("reup-10views-plan.json")
SKILL = Path(__file__).parent
OUT = Path.home() / "Videos/video-maker"
YTG = "youtube_growth.py"


def run(args, label):
    print(f"=== {label} ===")
    r = subprocess.run([sys.executable, YTG] + args, cwd=SKILL, text=True,
                       capture_output=True)
    out = (r.stdout or "") + (r.stderr or "")
    for line in out.splitlines():
        if any(k in line for k in ("SEO audit", "Duration gate", "Video ID:",
                                   "URL:", "published", "criado", "já existe",
                                   "failed", "Error", "FAIL", "already")):
            print(" ", line)
    if r.returncode != 0 and "FAIL" not in out and "Error" not in out:
        print(out[-800:])
    return r.returncode == 0, out


def make_txt(path, item):
    del_ = "═" * 63
    desc = "\n".join([item["title"]] + item["body"] + [
        "👉 Diagnóstico Grátis: https://fvs7.com.br/diagnostico-gratuito",
        item["tags"]])
    path.write_text(f"""{del_}
TÍTULO (para YouTube Shorts / Reels / TikTok)
{del_}

{item['title']}

{del_}
DESCRIÇÃO (copie e cole)
{del_}

{desc}

{del_}
HASHTAGS (para usar nos comentários ou descrição)
{del_}

{item['tags']}
""", encoding="utf-8")


def main():
    plan = json.loads(PLAN.read_text(encoding="utf-8"))
    batches = plan["batches"]
    done = plan.get("executed", [])

    if "--status" in sys.argv:
        for i, b in enumerate(batches, 1):
            mark = "EXECUTADO" if i in done else "pendente"
            print(f"Lote {i}: {len(b)} vídeos — {mark}")
        return 0

    if len(sys.argv) < 2 or not sys.argv[1].isdigit():
        print(__doc__)
        return 1
    n = int(sys.argv[1])
    if not 1 <= n <= len(batches):
        print(f"Lote inválido (1-{len(batches)})")
        return 1
    if n in done:
        print(f"Lote {n} já executado — nada a fazer.")
        return 0

    results = []
    for item in batches[n - 1]:
        stem, src = item["stem"], Path(item["src"])
        dst = OUT / f"{stem}.mp4"
        if not dst.exists():
            shutil.copy2(src, dst)
        make_txt(OUT / f"{stem}.txt", item)

        ok, out = run(["--yes", "upload", "--file", str(dst), "--force"],
                      f"UPLOAD {stem}")
        vid = None
        for line in out.splitlines():
            if "Video ID:" in line and "reup" not in line:
                vid = line.split("Video ID:")[-1].strip()
        if not ok or not vid:
            print(f"  FALHA no upload de {stem}")
            results.append((stem, None))
            continue

        run(["--yes", "publish-now", vid], f"PUBLISH {vid}")
        run(["--yes", "comment", vid], f"COMMENT {vid}")
        results.append((stem, vid))

    ok_ids = [v for _, v in results if v]
    print(f"\nLote {n}: {len(ok_ids)}/{len(batches[n-1])} publicados")
    for stem, vid in results:
        print(f"  {'OK ' if vid else 'ERRO'} {stem} {vid or ''}")
    if len(ok_ids) == len(batches[n - 1]):
        plan.setdefault("executed", []).append(n)
        PLAN.write_text(json.dumps(plan, ensure_ascii=False, indent=1),
                        encoding="utf-8")
        print(f"Lote {n} marcado como executado.")
    return 0 if len(ok_ids) == len(batches[n - 1]) else 1


if __name__ == "__main__":
    sys.exit(main())
