import os
import sys
import io
import json
import shutil
import subprocess
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

from utils.ffmpeg import find_ffmpeg, convert_to_mp3

QQ_MUSIC_PATHS = [
    Path.home() / "Music" / "QQ音乐",
    Path.home() / "Music" / "QQMusic",
    Path.home() / "Documents" / "QQ音乐",
    Path.home() / "Documents" / "QQMusic",
]

ENCRYPTED_EXTS = {
    ".mflac", ".mflac0", ".mflac1", ".mgg", ".mgg0", ".mgg1",
    ".qmcflac", ".qmc0", ".qmc3", ".qmc", ".qmcogg",
}

DECRYPT_TOOLS = {
    "um": {
        "name": "unlock-music CLI",
        "url": "https://github.com/unlock-music/cli/releases",
        "desc": "支持 qmc/mflac/mgg/ncm/kgm 等格式",
    },
    "qmc2-decoder": {
        "name": "QMC2-decoder",
        "url": "https://github.com/bczhc/qmc-decode/releases",
        "desc": "专门处理 mflac/mgg 格式",
    },
}


def find_decrypt_tool(tools_dir: Path) -> tuple[str, str] | None:
    tool_names = [
        ("um.exe", "um"), ("um", "um"),
        ("QMC2-decoder.exe", "qmc2-decoder"), ("qmc2-decoder.exe", "qmc2-decoder"),
        ("qmc-decode.exe", "qmc2-decoder"), ("qmcdump.exe", "qmc2-decoder"),
        ("nqdumpgo.exe", "nqdumpgo"),
    ]
    for name, tool_key in tool_names:
        tool_path = tools_dir / name
        if tool_path.exists():
            return tool_key, str(tool_path)
    return None


def find_qq_music_dir() -> Path | None:
    for p in QQ_MUSIC_PATHS:
        if p.exists():
            return p
    config_file = Path(__file__).parent.parent / "config.json"
    if config_file.exists():
        try:
            config = json.loads(config_file.read_text(encoding="utf-8"))
            custom_path = Path(config.get("qq_music_dir", ""))
            if custom_path.exists():
                return custom_path
        except Exception:
            pass
    return None


def scan_encrypted_files(source_dir: Path) -> list[Path]:
    files = []
    for ext in ENCRYPTED_EXTS:
        files.extend(source_dir.rglob(f"*{ext}"))
    return sorted(files)


def decrypt_file(tool_path: str, tool_name: str, input_file: Path, output_dir: Path) -> Path | None:
    try:
        if tool_name == "um":
            subprocess.run([tool_path, str(input_file)], capture_output=True, text=True,
                           cwd=str(output_dir), timeout=60)
            for suffix in (".flac", ".mp3", ".ogg"):
                decrypted = output_dir / (input_file.stem + suffix)
                if decrypted.exists():
                    return decrypted

        elif tool_name == "qmc2-decoder":
            suffix = ".flac" if "flac" in input_file.suffix else ".ogg"
            output_file = output_dir / (input_file.stem + suffix)
            subprocess.run([tool_path, str(input_file), str(output_file)],
                           capture_output=True, text=True, timeout=60)
            if output_file.exists():
                return output_file

        elif tool_name == "nqdumpgo":
            subprocess.run([tool_path, str(input_file), str(output_dir)],
                           capture_output=True, text=True, timeout=60)
            for suffix in (".flac", ".mp3", ".ogg"):
                decrypted = output_dir / (input_file.stem + suffix)
                if decrypted.exists():
                    return decrypted
                decrypted = input_file.parent / (input_file.stem + suffix)
                if decrypted.exists() and decrypted != input_file:
                    target = output_dir / (input_file.stem + suffix)
                    shutil.move(str(decrypted), str(target))
                    return target
    except Exception as e:
        print(f"  解密失败 {input_file.name}: {e}")
    return None


def process_file(args: tuple) -> dict:
    file_path, tool_path, tool_name, temp_dir, output_dir, ffmpeg_path, bitrate = args
    result = {"input": file_path, "decrypted": None, "mp3": None, "success": False, "error": None}

    try:
        decrypted = decrypt_file(tool_path, tool_name, file_path, temp_dir)
        if not decrypted:
            result["error"] = "解密失败"
            return result
        result["decrypted"] = decrypted

        mp3_file = output_dir / (file_path.stem + ".mp3")
        if convert_to_mp3(ffmpeg_path, decrypted, mp3_file, bitrate=bitrate):
            result["mp3"] = mp3_file
            result["success"] = True
        else:
            result["error"] = "转码失败"
    except Exception as e:
        result["error"] = str(e)

    return result


def main():
    print("=" * 60)
    print("⚠️  重要提示")
    print("=" * 60)
    print()
    print("QQ 音乐加密格式已多次升级，当前绝大多数解密方案已失效。")
    print()
    print("现状：")
    print("  • 降级客户端版本 → 服务器已拒绝旧版协议，无法登录/下载")
    print("  • unlock-music CLI → 对新版 mflac3/mgg2 等格式基本无解")
    print("  • qmc-decode → 同样停滞，无法处理新加密")
    print("  • 网上流传的密钥/脚本 → 多已过期，运行即报错")
    print()
    print("结论：这条路目前基本走不通，不建议再投入时间。")
    print()
    print("替代方案：")
    print("  1. 用本项目 audio_converter.py 转你已有的 m4a/ogg/flac 等")
    print("  2. 用猫抓扩展直接嗅探网页端的音频资源")
    print("  3. 用 yt-dlp/you-get 下载公开平台的音频")
    print()
    print("=" * 60)

    if input("\n仍要继续运行？(y/n): ").strip().lower() != "y":
        print("已退出")
        sys.exit(0)

    print("\n" + "=" * 60)
    print("QQ音乐加密文件批量解密转MP3工具")
    print("=" * 60)

    ffmpeg_path = find_ffmpeg()
    if not ffmpeg_path:
        print("\n❌ 未找到 FFmpeg")
        sys.exit(1)
    print(f"\n✅ FFmpeg: {ffmpeg_path}")

    tools_dir = Path(__file__).parent.parent / "tools"
    tools_dir.mkdir(exist_ok=True)

    decrypt_info = find_decrypt_tool(tools_dir)
    if not decrypt_info:
        print(f"\n❌ 未找到解密工具，请下载以下任一工具放到 {tools_dir} 目录：")
        for key, info in DECRYPT_TOOLS.items():
            print(f"\n   【{info['name']}】")
            print(f"   下载地址: {info['url']}")
            print(f"   说明: {info['desc']}")
        sys.exit(1)

    tool_name, tool_path = decrypt_info
    print(f"✅ 解密工具: {tool_name} ({tool_path})")

    qq_dir = find_qq_music_dir()
    if not qq_dir:
        print("\n❌ 未找到 QQ 音乐下载目录")
        custom = input("   请输入你的 QQ 音乐下载目录（或直接回车退出）: ").strip()
        if not custom:
            sys.exit(1)
        qq_dir = Path(custom)
        if not qq_dir.exists():
            print(f"❌ 目录不存在: {qq_dir}")
            sys.exit(1)

    print(f"✅ QQ音乐目录: {qq_dir}")

    print("\n🔍 扫描加密文件中...")
    encrypted_files = scan_encrypted_files(qq_dir)

    if not encrypted_files:
        print("❌ 未找到加密音频文件")
        sys.exit(1)

    print(f"✅ 找到 {len(encrypted_files)} 个加密文件")
    for f in encrypted_files[:5]:
        print(f"   - {f.name}")
    if len(encrypted_files) > 5:
        print(f"   ... 还有 {len(encrypted_files) - 5} 个")

    if input(f"\n📝 是否开始处理这 {len(encrypted_files)} 个文件？(y/n): ").strip().lower() != "y":
        print("已取消")
        sys.exit(0)

    output_dir = Path(__file__).parent.parent / "output" / "mp3"
    temp_dir = Path(__file__).parent.parent / "output" / "temp"
    output_dir.mkdir(parents=True, exist_ok=True)
    temp_dir.mkdir(parents=True, exist_ok=True)

    print(f"\n🚀 开始处理（并发数: 4）...")
    print("-" * 60)

    bitrate = input("   请输入 MP3 码率 (默认 320k): ").strip() or "320k"

    args_list = [
        (f, tool_path, tool_name, temp_dir, output_dir, ffmpeg_path, bitrate)
        for f in encrypted_files
    ]

    success_count = 0
    fail_count = 0
    failed_files = []

    with ThreadPoolExecutor(max_workers=4) as executor:
        futures = {executor.submit(process_file, args): args[0] for args in args_list}
        for future in as_completed(futures):
            result = future.result()
            file_name = result["input"].name

            if result["success"]:
                print(f"  ✅ {file_name} → {result['mp3'].name}")
                success_count += 1
            else:
                print(f"  ❌ {file_name}: {result['error']}")
                fail_count += 1
                failed_files.append((file_name, result["error"]))

    shutil.rmtree(temp_dir, ignore_errors=True)

    print("\n" + "=" * 60)
    print("处理完成")
    print(f"  成功: {success_count}")
    print(f"  失败: {fail_count}")
    print(f"  输出目录: {output_dir}")

    if failed_files:
        print("\n失败的文件:")
        for name, error in failed_files:
            print(f"  - {name}: {error}")

    print("=" * 60)


if __name__ == "__main__":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8")
    main()
