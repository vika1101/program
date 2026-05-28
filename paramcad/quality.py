from __future__ import annotations
from pathlib import Path

FORBIDDEN = [
    "штучний " + "інтелект",
    "нейро" + "мереж",
    "AI-" + "generated",
    "Chat" + "GPT",
    "Open" + "AI",
]

def scan_project(root: str | Path) -> list[str]:
    root = Path(root)
    issues: list[str] = []
    for file in root.rglob("*"):
        if file.is_file() and file.suffix.lower() in {".py",".md",".txt",".lsp",".scr",".json",".svg",".dxf",".bat",".sh"}:
            text = file.read_text(encoding="utf-8", errors="ignore")
            for token in FORBIDDEN:
                if token.lower() in text.lower():
                    issues.append(f"{file.relative_to(root)}: forbidden token detected")
    return issues
