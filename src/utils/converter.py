from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

from .ffmpeg import convert_to_mp3

SUPPORTED_EXTS = {
    ".m4a", ".ogg", ".flac", ".wav", ".aac", ".wma",
    ".mp4", ".opus", ".mp3",
}


def collect_files(source: Path, recursive: bool = True) -> list[Path]:
    if source.is_file():
        return [source] if source.suffix.lower() in SUPPORTED_EXTS else []

    globber = source.rglob("*") if recursive else source.iterdir()
    files = [f for f in globber if f.is_file() and f.suffix.lower() in SUPPORTED_EXTS]
    return sorted(files)


def batch_convert(
    ffmpeg_path: Path,
    files: list[Path],
    output_dir: Path,
    quality: str = "2",
    bitrate: str | None = None,
    workers: int = 4,
    verbose: bool = True,
) -> dict:
    output_dir.mkdir(parents=True, exist_ok=True)

    results = {"success": [], "failed": []}

    def _task(f: Path) -> tuple[Path, bool]:
        out = output_dir / (f.stem + ".mp3")
        ok = convert_to_mp3(ffmpeg_path, f, out, quality=quality, bitrate=bitrate)
        return f, ok

    with ThreadPoolExecutor(max_workers=workers) as executor:
        futures = {executor.submit(_task, f): f for f in files}
        for future in as_completed(futures):
            f, ok = future.result()
            if ok:
                results["success"].append(f)
                if verbose:
                    print(f"  ✅ {f.name}")
            else:
                results["failed"].append(f)
                if verbose:
                    print(f"  ❌ {f.name}")

    return results
