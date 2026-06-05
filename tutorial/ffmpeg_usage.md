# FFmpeg 音频转换速查

## 安装 FFmpeg

```bash
# Windows (choco)
choco install ffmpeg

# Windows (winget)
winget install Gyan.FFmpeg

# macOS
brew install ffmpeg

# Ubuntu/Debian
sudo apt install ffmpeg
```

也可手动下载：https://ffmpeg.org/download.html

---

## 常用转换命令

### M4A → MP3

```bash
ffmpeg -i input.m4a -codec:a libmp3lame -q:a 2 output.mp3
```

### OGG → MP3

```bash
ffmpeg -i input.ogg -codec:a libmp3lame -q:a 2 output.mp3
```

### FLAC → MP3

```bash
ffmpeg -i input.flac -codec:a libmp3lame -q:a 2 output.mp3
```

### WAV → MP3

```bash
ffmpeg -i input.wav -codec:a libmp3lame -q:a 2 output.mp3
```

### MP4 提取音频 → MP3

```bash
ffmpeg -i input.mp4 -vn -codec:a libmp3lame -q:a 2 output.mp3
```

---

## 质量参数说明

| 参数 | 说明 |
|------|------|
| `-q:a 0` | 最高质量，约 245kbps |
| `-q:a 2` | 接近无损，约 190kbps（推荐） |
| `-q:a 4` | 标准质量，约 165kbps |
| `-q:a 6` | 较低质量，约 115kbps |
| `-b:a 320k` | 固定码率 320kbps |
| `-b:a 128k` | 固定码率 128kbps |

---

## 批量转换（命令行）

### Windows PowerShell

```powershell
Get-ChildItem *.m4a | ForEach-Object {
    ffmpeg -i $_.Name -codec:a libmp3lame -q:a 2 ($_.BaseName + ".mp3")
}
```

### Bash

```bash
for f in *.m4a; do
    ffmpeg -i "$f" -codec:a libmp3lame -q:a 2 "${f%.m4a}.mp3"
done
```

---

## 保留元数据

```bash
ffmpeg -i input.m4a -codec:a libmp3lame -q:a 2 -map_metadata 0 -id3v2_version 3 output.mp3
```

`-map_metadata 0` 保留原文件的标题、艺术家等标签信息。
