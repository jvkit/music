import sys
import io
from pathlib import Path

from utils.ffmpeg import find_ffmpeg
from utils.converter import collect_files, batch_convert, SUPPORTED_EXTS


def main():
    ffmpeg = find_ffmpeg()
    if not ffmpeg:
        print("❌ 未找到 FFmpeg，请先安装")
        print("   Windows: choco install ffmpeg 或 winget install Gyan.FFmpeg")
        print("   手动: https://ffmpeg.org/download.html")
        sys.exit(1)
    print(f"✅ FFmpeg: {ffmpeg}")

    raw = input("请输入音频文件或目录路径: ").strip().strip('"')
    source = Path(raw)
    if not source.exists():
        print(f"❌ 路径不存在: {source}")
        sys.exit(1)

    output_dir = Path(__file__).parent.parent / "output" / "converted"

    files = collect_files(source)
    if not files:
        print(f"❌ 未找到支持的音频文件，支持格式: {', '.join(sorted(SUPPORTED_EXTS))}")
        sys.exit(1)

    print(f"✅ 找到 {len(files)} 个文件")
    for f in files[:5]:
        print(f"   - {f.name}")
    if len(files) > 5:
        print(f"   ... 还有 {len(files) - 5} 个")

    if input("\n开始转换？(y/n): ").strip().lower() != "y":
        print("已取消")
        return

    results = batch_convert(ffmpeg, files, output_dir)
    print(f"\n完成: 成功 {len(results['success'])}, 失败 {len(results['failed'])}")
    print(f"输出: {output_dir}")


if __name__ == "__main__":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8")
    main()
