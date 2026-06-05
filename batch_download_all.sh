#!/bin/bash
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
        --no-playlist --no-overwrites \
        --default-search ytsearch1 \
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
download "周杰伦" "晴天"
download "周杰伦" "稻香"
download "孟维来" "野人"
download "张信哲" "太想爱你"
download "张学友" "情书"
download "张碧晨" "年轮"
download "张碧晨" "笼"
download "张靓颖" "野心家"
download "杨丞琳" "雨爱"
download "杨宗纬 宝石Gem 王宇宙Leto" "若月亮没来 Live"
download "林俊杰" "心墙"
download "毛不易" "呓语 Live"
download "王力宏" "天地龙鳞"
download "王力宏 谭维维" "缘分一道桥"
download "王心凌" "第一次爱的人"
download "王菲" "如愿"
download "田馥甄" "小幸运"
download "白小白" "人生路漫漫"
download "程响" "四季予你"
download "蔡健雅" "Letting Go"
download "蔡健雅" "红色高跟鞋"
download "蔡健雅" "越来越不懂"
download "薛之谦" "动物世界"
download "薛之谦" "天外来物"
download "郁可唯" "路过人间"
download "郭静" "心墙"
download "陈奕迅" "孤独患者"
download "颜人中" "下一个天亮"
download "鹿晗" "我们的明天"
download "黄绮珊 希林娜依高" "是妈妈是女儿"
download "黄霄雲" "星辰大海"

echo "全部下载完成"
