"""Gerçek oyuncu görünümlü film, Veo'nun kendi sesiyle (dudak uyumlu replik + ortam sesi).
Kullanım: python scripts/gercek_film2.py video/film/siper2.json <cikti_klasoru>
Ortam: GOOGLE_VERTEX_TOKEN, VERTEX_VIDEO_MODEL, REF_HADI, REF_YURU. Altyazı yok, ayrı TTS yok."""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(KOK, "scripts"))
import veo_video

REF = {"hadi": os.environ.get("REF_HADI") or f"{KOK}/assets/kart/gercek-hadi.png",
       "yuru": os.environ.get("REF_YURU") or f"{KOK}/assets/kart/gercek-yuru.png"}


def sh(*a):
    subprocess.run(a, check=True)


def sahne(s, ortak, d):
    yol = f"{d}/sahne-{s['ad']}.mp4"
    if os.path.exists(yol):
        return yol
    os.environ["VEO_EK_REFERANS"] = ""
    for deneme in range(3):
        try:
            if deneme >= 1:
                os.environ["VEO_COZUNURLUK"] = "720p"
            veo_video.vertex_veo(REF[s["ana"]], yol, f"{s['istem']} {ortak}")
            return yol
        except RuntimeError as e:
            print(f"::warning title=Veo {s['ad']} deneme {deneme+1}::{str(e)[:300]}", flush=True)
    raise SystemExit(f"Sahne {s['ad']} üretilemedi")


def main():
    spec = json.load(open(sys.argv[1]))
    cikti = sys.argv[2]
    d = os.path.join(cikti, "ara")
    os.makedirs(d, exist_ok=True)
    os.environ.update({"VEO_SES": "1", "VEO_ORAN": "16:9", "VEO_COZUNURLUK": "1080p"})
    with ThreadPoolExecutor(max_workers=4) as ex:
        klipler = list(ex.map(lambda s: sahne(s, spec["ortak"], d), spec["sahneler"]))
    with open(f"{d}/liste.txt", "w") as f:
        for s, k in zip(spec["sahneler"], klipler):
            kes = f"{d}/kes-{s['ad']}.mp4"
            sh("ffmpeg", "-y", "-v", "error", "-i", k, "-t", str(s.get("sure", 8)), "-r", "24",
               "-vf", "scale=1920:1080:flags=lanczos", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p",
               "-af", "aresample=48000,afade=t=in:d=0.05,afade=t=out:st=%.2f:d=0.15" % (s.get("sure", 8) - 0.15),
               "-ac", "2", "-c:a", "aac", "-b:a", "192k", kes)
            f.write(f"file '{kes}'\n")
    ham = f"{d}/ham.mp4"
    sh("ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", f"{d}/liste.txt", "-c", "copy", ham)
    ses = ["-af", "loudnorm=I=-16:TP=-1.5"]
    sh("ffmpeg", "-y", "-v", "error", "-i", ham, *ses, "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p",
       "-c:a", "aac", "-b:a", "192k", f"{cikti}/tr-yatay.mp4")
    sh("ffmpeg", "-y", "-v", "error", "-i", ham, *ses, "-vf", "crop=ih*9/16:ih,scale=1080:1920:flags=lanczos",
       "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", f"{cikti}/tr-dikey.mp4")
    print("::notice title=Film::bitti", flush=True)


main()
