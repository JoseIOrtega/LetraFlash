from pathlib import Path
from typing import Protocol
import unicodedata


def normalize_word(word: str) -> str:
    cleaned = word.strip().upper()
    result = []
    for ch in cleaned:
        if ch == "Ñ":
            result.append(ch)
        else:
            decomposed = unicodedata.normalize("NFD", ch)
            result.append("".join(c for c in decomposed if unicodedata.category(c) != "Mn"))
    return "".join(result)


class WordDictionary(Protocol):
    def is_valid(self, word: str) -> bool: ...


class InMemoryDictionary:
    def __init__(self, words: set[str]):
        self._words = {normalize_word(w) for w in words if w.strip()}

    def is_valid(self, word: str) -> bool:
        return normalize_word(word) in self._words

    @classmethod
    def from_file(cls, path: str | Path, length: int = 4) -> "InMemoryDictionary":
        file_path = Path(path)
        if not file_path.exists():
            raise FileNotFoundError(f"No se encontró el diccionario en {file_path}")
        words: set[str] = set()
        with file_path.open("r", encoding="utf-8") as f:
            for line in f:
                w = normalize_word(line)
                if len(w) == length and (w.isalpha() or "Ñ" in w):
                    if all((ch.isalpha() and ch.isascii()) or ch == "Ñ" for ch in w):
                        words.add(w)
        return cls(words)