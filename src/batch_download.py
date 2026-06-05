"""
批量从 YouTube Music 下载歌曲并转 MP3
"""
import subprocess
import sys
from pathlib import Path

OUTPUT_DIR = Path("output/youtube_mp3")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

SONGS = [
    ("邓紫棋", "句号"),
    ("邓紫棋", "唯一"),
    ("LBI利比", "跳楼机"),
    ("jaycd", "彩云追月 钢琴曲"),
    ("五月天", "突然好想你"),
    ("伯爵Johnny 唐伯虎Annie", "伯虎说"),
    ("凤凰传奇", "全是爱"),
    ("凤凰传奇", "奢香夫人"),
    ("凤凰传奇", "山河图"),
    ("凤凰传奇", "郎的诱惑"),
    ("单依纯", "永不失联的爱 Live"),
    ("叶炫清", "九张机"),
    ("司马缸砸光", "忍住 我把想念忍住"),
    ("周杰伦", "可爱女人"),
    ("周杰伦", "告白气球"),
    ("周杰伦", "晴天"),
    ("周杰伦", "稻香"),
    ("孟维来", "野人"),
]


def download_song(artist, title):
    query = f"{artist} {title} audio"
    safe_name = f"{artist} - {title}".replace("/", "_").replace("\\", "_")
    output_path = OUTPUT_DIR / f"{safe_name}.%(ext)s"

    cmd = [
        sys.executable, "-m", "yt_dlp",
        "-x", "--audio-format", "mp3", "--audio-quality", "0",
        "--no-playlist", "--no-overwrites",
        "--default-search", "ytsearch1",
        "--match-filter", "!is_live",
        "-o", str(output_path),
        query,
    ]

    print(f"\n>>> 下载: {artist} - {title}")
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)

    if result.returncode == 0:
        print(f"✓ 成功: {safe_name}")
        return True
    else:
        # 尝试纯音乐/Instrumental 版本
        query2 = f"{artist} {title} instrumental"
        cmd[-1] = query2
        print(f"  重试 (instrumental): {query2}")
        result2 = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        if result2.returncode == 0:
            print(f"✓ 成功 (instrumental): {safe_name}")
            return True
        else:
            print(f"✗ 失败: {safe_name}")
            print(f"  错误: {result.stderr[:200]}")
            return False


def main():
    success = 0
    fail = 0
    failed_songs = []

    for artist, title in SONGS:
        if download_song(artist, title):
            success += 1
        else:
            fail += 1
            failed_songs.append((artist, title))

    print(f"\n{'='*50}")
    print(f"完成: 成功 {success}, 失败 {fail}")
    print(f"输出目录: {OUTPUT_DIR}")
    if failed_songs:
        print(f"\n失败的歌曲:")
        for artist, title in failed_songs:
            print(f"  - {artist} - {title}")
    print(f"{'='*50}")


if __name__ == "__main__":
    main()
