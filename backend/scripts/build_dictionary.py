from pathlib import Path
import sys
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.domain.dictionary import normalize_word  # noqa: E402

SOURCES = [
    "https://raw.githubusercontent.com/words/anagrams/main/data/es.txt",
    "https://raw.githubusercontent.com/LibreOffice/dictionaries/master/es/es_ES.dic",
    "https://raw.githubusercontent.com/hermitdave/FrequencyWords/master/content/2018/es/es_50k.txt",
]

OUTPUT_PATH = ROOT / "app" / "api" / "data" / "palabras_4.txt"


def extract_words(raw_text: str) -> list[str]:
    words: list[str] = []
    for line in raw_text.splitlines():
        line = line.strip()
        if not line or line.isdigit():
            continue
        if "/" in line:
            token = line.split("/", 1)[0].strip()
        else:
            token = line.split()[0].strip()
        if token:
            words.append(token)
    return words

def main() -> None:
    collected: set[str] = set()
    loaded = 0

    for url in SOURCES:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "LetraFlash-Builder/1.0"})
            with urllib.request.urlopen(req, timeout=20) as resp:
                text = resp.read().decode("utf-8", errors="ignore")
            for token in extract_words(text):
                word = normalize_word(token)
                if len(word) == 4 and all((ch.isalpha() and ch.isascii()) or ch == "Ñ" for ch in word):
                    collected.add(word)
            loaded += 1
            print(f"OK {url} -> acumulado {len(collected)}")
        except Exception as exc:
            print(f"AVISO {url}: {exc}")

    if loaded == 0:
        raise RuntimeError("No se pudo descargar ninguna fuente abierta.")

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text("\n".join(sorted(collected)) + "\n", encoding="utf-8")
    print(f"Listo: {OUTPUT_PATH} ({len(collected)} palabras)")


if __name__ == "__main__":
    main()