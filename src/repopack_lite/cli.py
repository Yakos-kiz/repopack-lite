import argparse
import fnmatch
import os
from pathlib import Path

DEFAULT_IGNORES = {
    ".git",
    ".hg",
    ".svn",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".venv",
    "venv",
    "env",
    "node_modules",
    "dist",
    "build",
    ".idea",
    ".vscode",
    ".DS_Store",
}

BINARY_EXTENSIONS = {
    ".png", ".jpg", ".jpeg", ".gif", ".ico", ".webp", ".svg",
    ".pdf", ".zip", ".tar", ".gz", ".7z", ".rar",
    ".exe", ".dll", ".so", ".dylib", ".bin", ".pt", ".safetensors", ".gguf",
    ".mp3", ".mp4", ".wav", ".avi", ".mov",
    ".woff", ".woff2", ".ttf", ".eot", ".pyc", ".pyo",
}


def load_gitignore(root: Path) -> list[str]:
    gitignore = root / ".gitignore"
    patterns = []
    if gitignore.is_file():
        for line in gitignore.read_text(encoding="utf-8", errors="ignore").splitlines():
            line = line.strip()
            if line and not line.startswith("#"):
                patterns.append(line.rstrip("/"))
    return patterns


def is_ignored(path: Path, root: Path, gitignore_patterns: list[str]) -> bool:
    rel_path = path.relative_to(root).as_posix()
    for part in path.relative_to(root).parts:
        if part in DEFAULT_IGNORES:
            return True
    for pattern in gitignore_patterns:
        if fnmatch.fnmatch(path.name, pattern) or fnmatch.fnmatch(rel_path, pattern):
            return True
    return False


def is_text_file(path: Path) -> bool:
    if path.suffix.lower() in BINARY_EXTENSIONS:
        return False
    try:
        with path.open("rb") as f:
            chunk = f.read(1024)
            return b"\x00" not in chunk
    except OSError:
        return False


def collect_files(root: Path, max_kb: int) -> list[Path]:
    patterns = load_gitignore(root)
    valid_files = []
    for dirpath, dirnames, filenames in os.walk(root):
        current_dir = Path(dirpath)
        dirnames[:] = [
            d for d in sorted(dirnames)
            if not is_ignored(current_dir / d, root, patterns)
        ]
        for fname in sorted(filenames):
            fpath = current_dir / fname
            if is_ignored(fpath, root, patterns):
                continue
            if fpath.stat().st_size > max_kb * 1024:
                continue
            if is_text_file(fpath):
                valid_files.append(fpath)
    return valid_files


def build_output(root: Path, files: list[Path]) -> str:
    lines = [
        f"# Repository Context: `{root.name}`\n",
        "## Directory Structure\n```text",
    ]
    for f in files:
        lines.append(f.relative_to(root).as_posix())
    lines.append("```\n\n## File Contents\n")

    for f in files:
        rel = f.relative_to(root).as_posix()
        ext = f.suffix.lstrip(".") or "text"
        content = f.read_text(encoding="utf-8", errors="replace")
        lines.append(f"### `{rel}`\n```{ext}\n{content}\n```\n")

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(
        prog="repopack",
        description="Pack a codebase into a single LLM-ready Markdown file.",
    )
    parser.add_argument(
        "path",
        nargs="?",
        default=".",
        help="Target directory to pack (defaults to current directory)",
    )
    parser.add_argument(
        "-o", "--output",
        default="repo-context.md",
        help="Output Markdown filename (default: repo-context.md)",
    )
    parser.add_argument(
        "--max-kb",
        type=int,
        default=500,
        help="Skip files larger than this size in KB (default: 500)",
    )
    args = parser.parse_args()

    root = Path(args.path).resolve()
    if not root.is_dir():
        raise SystemExit(f"Error: '{root}' is not a valid directory.")

    output_path = Path(args.output).resolve()
    files = [f for f in collect_files(root, args.max_kb) if f != output_path]
    packed_text = build_output(root, files)
    output_path.write_text(packed_text, encoding="utf-8")

    est_tokens = len(packed_text) // 4
    print(f"Packed {len(files)} files -> {output_path.name}")
    print(f"Estimated size: ~{est_tokens:,} tokens ({len(packed_text):,} chars)")


if __name__ == "__main__":
    main()