import sys
import io
from pathlib import Path

from utils.ffmpeg import find_ffmpeg


def check_ffmpeg():
    path = find_ffmpeg()
    if path:
        print(f"[OK] FFmpeg: {path}")
        return True
    print("[FAIL] FFmpeg 未找到")
    print("   安装方法:")
    print("   - choco install ffmpeg")
    print("   - winget install Gyan.FFmpeg")
    print("   - 手动: https://ffmpeg.org/download.html")
    return False


def check_decrypt_tool():
    tools_dir = Path(__file__).parent.parent / "tools"
    tools_dir.mkdir(exist_ok=True)

    patterns = [
        "um*.exe", "QMC2*.exe", "qmc*.exe",
        "um", "QMC2*", "qmc*", "nqdumpgo*.exe",
    ]
    tools = []
    for pat in patterns:
        tools.extend(tools_dir.glob(pat))

    if tools:
        print(f"[OK] 解密工具 ({len(tools)} 个):")
        for t in tools:
            print(f"   - {t.name}")
        return True

    print("[FAIL] 未找到解密工具")
    print(f"   放入目录: {tools_dir}")
    print("   推荐: unlock-music CLI / QMC2-decoder")
    return False


def check_qq_music_dir():
    paths = [
        Path.home() / "Music" / "QQ音乐",
        Path.home() / "Music" / "QQMusic",
        Path.home() / "Documents" / "QQ音乐",
        Path.home() / "Documents" / "QQMusic",
    ]
    for p in paths:
        if p.exists():
            exts = {".mflac", ".mgg", ".qmcflac", ".qmc0", ".qmc3"}
            music_files = [f for f in p.rglob("*") if f.suffix in exts]
            print(f"[OK] QQ音乐目录: {p}")
            print(f"   加密文件: {len(music_files)} 个")
            return True
    print("[FAIL] 未找到 QQ 音乐下载目录")
    return False


def main():
    print("=" * 60)
    print("环境检测")
    print("=" * 60)

    results = [
        ("FFmpeg", check_ffmpeg()),
        ("解密工具", check_decrypt_tool()),
        ("QQ音乐目录", check_qq_music_dir()),
    ]

    print("\n" + "=" * 60)
    all_ok = all(r[1] for r in results)
    if all_ok:
        print("[OK] 环境检查通过")
    else:
        print("[FAIL] 环境检查未通过")
    print("=" * 60)
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8")
    sys.exit(main())
