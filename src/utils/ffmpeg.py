import shutil
import subprocess
from pathlib import Path


def find_ffmpeg() -> Path | None:
    path = shutil.which("ffmpeg")
    if path:
        return Path(path)

    candidates = [
        Path(__file__).parent.parent.parent / "tools" / "ffmpeg.exe",
        Path("C:/ffmpeg/bin/ffmpeg.exe"),
        Path("C:/Program Files/ffmpeg/bin/ffmpeg.exe"),
        Path.home() / "ffmpeg" / "bin" / "ffmpeg.exe",
    ]
    for p in candidates:
        if p.exists():
            return p
    return None


def convert_audio(
    ffmpeg_path: Path,
    input_path: Path,
    output_path: Path,
    codec: str = "libmp3lame",
    quality: str | None = None,
    bitrate: str | None = None,
    extra_args: list[str] | None = None,
) -> bool:
    cmd = [str(ffmpeg_path), "-y", "-i", str(input_path), "-codec:a", codec]

    if bitrate:
        cmd.extend(["-b:a", bitrate])
    elif quality:
        cmd.extend(["-q:a", quality])

    if extra_args:
        cmd.extend(extra_args)

    cmd.append(str(output_path))

    try:
        result = subprocess.run(cmd, capture_output=True, timeout=120)
        return result.returncode == 0
    except Exception:
        return False


def convert_to_mp3(
    ffmpeg_path: Path,
    input_path: Path,
    output_path: Path,
    quality: str = "2",
    bitrate: str | None = None,
) -> bool:
    extra = ["-map_metadata", "0", "-id3v2_version", "3"]
    return convert_audio(
        ffmpeg_path, input_path, output_path,
        codec="libmp3lame", quality=quality if not bitrate else None,
        bitrate=bitrate, extra_args=extra,
    )
