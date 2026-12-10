"""Hadi ve Yürü'nün gerçek oyuncu görünümlü (photorealistic) portreleri: çizgi karakter referansından Vertex görsel modeliyle.
Kullanım: python scripts/gercek_portre.py <cikti_klasoru> [kac_secenek=2]
Ortam: GOOGLE_VERTEX_TOKEN. Çıktı: <kim>-<no>.png (hadi, yuru). Gerçek kişi, ülke, bayrak, arma, yazı yok."""
import base64, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gemini_gorsel as g

MODELLER = [m for m in [os.environ.get("GEMINI_GORSEL_MODEL", "").strip(), "gemini-3-pro-image-preview",
                        "gemini-3-pro-image", "gemini-3.1-flash-image"] if m]
STIL = ("Photorealistic live-action cinematic portrait of a REAL human actor, shot on 35mm film, natural skin texture with pores "
        "and fine wrinkles, warm low desert light, shallow depth of field, medium shot from the waist up, looking at the camera. "
        "The man is the live-action version of the cartoon character in the reference image: keep the same face shape, "
        "mustache, glasses and expression, but as a believable real person, NOT a cartoon, NOT an illustration. "
        "He wears a worn, dusty, patched khaki-brown early twentieth-century infantry uniform and a battered khaki wool field cap with a long neck flap (Ottoman-era kabalak style, no steel helmet), "
        "generic costume with no insignia, no badges, no flags, no emblems. Background: a sandy trench in an empty desert at dawn. "
        "No text, no letters, no numbers, no logos anywhere in the image.")
KISI = {
    "hadi": "Hadi: cheerful, round-faced, slightly stocky man in his mid-forties with a thick black mustache and warm, "
            "expressive, easily excitable eyes, a wide goofy half-smile. He does NOT wear glasses.",
    "yuru": "Yuru: serious, lean man in his mid-fifties with rectangular glasses, grey at the temples, a black mustache, "
            "a flat deadpan mouth and a tired, unimpressed look.",
}


def uret(kim, no, yol):
    govde = {"contents": [{"role": "user", "parts": [g._resim(g._ref(kim)), {"text": KISI[kim] + " " + STIL}]}],
             "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": "3:4"}}}
    son = None
    for model in MODELLER:
        try:
            y = g._istek(f"models/{model}:generateContent", govde)
        except RuntimeError as e:
            son = e
            print(f"::warning title=Portre {kim} {model}::{str(e)[:250]}", flush=True)
            continue
        for aday in y.get("candidates", []):
            for p in aday.get("content", {}).get("parts", []):
                v = p.get("inline_data") or p.get("inlineData")
                if v and v.get("data"):
                    open(yol, "wb").write(base64.b64decode(v["data"]))
                    print(f"::notice title=Portre::{os.path.basename(yol)} ({model})", flush=True)
                    return
        son = RuntimeError(f"{model}: görsel dönmedi {str(y.get('promptFeedback', ''))[:200]}")
    raise SystemExit(f"Portre üretilemedi: {son}")


def main():
    cikti = sys.argv[1]
    kac = int(sys.argv[2]) if len(sys.argv) > 2 else 2
    os.makedirs(cikti, exist_ok=True)
    for kim in ("hadi", "yuru"):
        for no in range(1, kac + 1):
            uret(kim, no, f"{cikti}/{kim}-{no}.png")


main()
