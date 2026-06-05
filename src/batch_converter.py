import sys
import io
import argparse
from pathlib import Path

from utils.ffmpeg import find_ffmpeg
from utils.converter import collect_files, batch_convert, SUPPORTED_EXTS


def main():
    parser = argparse.ArgumentParser(description="批量音频转 MP3")
    parser.add_argument("input", nargs="+", help="输入文件或目录（可传多个）")
    parser.add_argument("-o", "--output", default=None, help="输出目录")
    parser.add_argument("-q", "--quality", default="2", help="VBR 质量 0-9（默认 2）")
    parser.add_argument("-b", "--bitrate", default=None, help="固定码率，如 320k")
    parser.add_argument("-w", "--workers", type=int, default=4, help="并发数（默认 4）")
    parser.add_argument("--flat", action="store_true", help="不递归子目录")
    args = parser.parse_args()

    ffmpeg = find_ffmpeg()
    if not ffmpeg:
        print("❌ 未找到 FFmpeg")
        sys.exit(1)

    output_dir = Path(args.output) if args.output else Path(__file__).parent.parent / "output" / "converted"

    all_files = []
    for raw in args.input:
        p = Path(raw.strip().strip('"'))
        if not p.exists():
            print(f"⚠️  跳过不存在路径: {p}")
            continue
        all_files.extend(collect_files(p, recursive=not args.flat))

    # 去重并保持顺序
    seen = set()
    files = []
    for f in all_files:
        key = f.resolve()
        if key not in seen:
            seen.add(key)
            files.append(f)

    if not files:
        print("❌ 未找到支持的音频文件")
        sys.exit(1)

    print(f"转换 {len(files)} 个文件 → {output_dir}")
    results = batch_convert(
        ffmpeg, files, output_dir,
        quality=args.quality, bitrate=args.bitrate, workers=args.workers,
    )
    print(f"\n完成: 成功 {len(results['success'])}, 失败 {len(results['failed'])}")


if __name__ == "__main__":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8")
    main()
