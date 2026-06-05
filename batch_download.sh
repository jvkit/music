#!/bin/bash
set -e
PROXY="http://127.0.0.1:7890"
FFMPEG="tools/ffmpeg.exe"
OUT="output/youtube_mp3"
mkdir -p "$OUT"

download() {
    local artist="$1"
    local title="$2"
    local query="${artist} ${title} audio"
    echo ">>> 下载: ${artist} - ${title}"
    python -m yt_dlp --proxy "$PROXY" --ffmpeg-location "$FFMPEG" \
        -x --audio-format mp3 --audio-quality 0 \
        --no-playlist --default-search ytsearch1 \
        --match-filter "!is_live" \
        -o "${OUT}/%(title)s.%(ext)s" \
        "$query" 2>&1 | tail -5
}

download "邓紫棋" "句号"
download "邓紫棋" "唯一"
download "LBI利比" "跳楼机"
download "jaycd" "彩云追月 钢琴曲"
download "五月天" "突然好想你"
download "伯爵Johnny 唐伯虎Annie" "伯虎说"
download "凤凰传奇" "全是爱"
download "凤凰传奇" "奢香夫人"
download "凤凰传奇" "山河图"
download "凤凰传奇" "郎的诱惑"
download "单依纯" "永不失联的爱 Live"
download "叶炫清" "九张机"
download "司马缸砸光" "忍住 我把想念忍住"
download "周杰伦" "可爱女人"
download "周杰伦" "告白气球"
download "周杰伦" "稻香"
download "孟维来" "野人"

echo "批量下载完成"
