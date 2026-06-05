# 音频格式批量转换工具

支持 m4a / ogg / flac / wav / aac 等常见格式批量转为 MP3，同时保留 QQ 音乐解密相关脚本（已标注现状）。

## 功能一览

| 脚本 | 用途 | 交互方式 |
|------|------|----------|
| `audio_converter.py` | 通用音频转 MP3 | 交互式，输入路径即可 |
| `batch_converter.py` | 通用音频批量转 MP3 | 命令行，支持多路径/参数 |
| `qq_music_converter.py` | QQ 音乐加密文件解密转 MP3 | 交互式（含劝退提示） |
| `check_env.py` | 环境依赖检测 | 一键检查 |

## 快速开始

### 1. 环境准备

**Python 3.9+** 和 **FFmpeg** 是必需的。

```bash
# 安装 FFmpeg（Windows）
choco install ffmpeg
# 或
winget install Gyan.FFmpeg

# 验证
ffmpeg -version
```

也可把 `ffmpeg.exe` 放到本项目的 `tools/` 目录下，脚本会自动识别。

### 2. 通用音频转 MP3

#### 交互式（最简单）

```bash
cd src
python audio_converter.py
# 按提示输入文件或目录路径即可
```

#### 命令行批量（推荐）

```bash
# 转整个文件夹
cd src
python batch_converter.py "C:/Users/xxx/Desktop/music"

# 转多个文件
cd src
python batch_converter.py "song1.ogg" "song2.m4a" "song3.flac"

# 指定输出目录和质量
cd src
python batch_converter.py "C:/Users/xxx/Desktop/music" -o "D:/output" -q 2 -w 8
```

参数说明：

| 参数 | 说明 |
|------|------|
| `input` | 文件或目录路径，可传多个 |
| `-o, --output` | 输出目录，默认 `../output/converted` |
| `-q, --quality` | VBR 质量 0-9，默认 2（约 190kbps） |
| `-b, --bitrate` | 固定码率，如 `320k` |
| `-w, --workers` | 并发数，默认 4 |
| `--flat` | 不递归子目录 |

### 3. QQ 音乐加密文件处理

**请先阅读 [QQ 音乐解密现状](tutorial/qq_music_decrypt_warning.md)。**

```bash
cd src
python qq_music_converter.py
```

脚本启动时会展示当前解密方案的可行性说明，确认后继续。

### 4. 环境检测

不确定依赖是否齐备？先跑检测：

```bash
cd src
python check_env.py
```

## 支持的输入格式

`.m4a` `.ogg` `.flac` `.wav` `.aac` `.wma` `.mp4` `.opus` `.mp3`

输出均为 MP3（使用 LAME 编码器）。

## 目录结构

```
├── src/                        # 源代码
│   ├── check_env.py            # 环境检测
│   ├── audio_converter.py      # 交互式通用转换
│   ├── batch_converter.py      # 命令行批量转换
│   ├── qq_music_converter.py   # QQ 音乐解密（含现状说明）
│   └── utils/                  # 公共模块
│       ├── ffmpeg.py           # FFmpeg 查找与调用
│       └── converter.py        # 批量转换逻辑
├── tools/                      # 外部工具（FFmpeg、解密工具）
├── output/                     # 转换输出目录
├── tutorial/                   # 使用教程
│   ├── ffmpeg_usage.md         # FFmpeg 命令速查
│   └── qq_music_decrypt_warning.md  # QQ 音乐解密现状
├── tests/                      # 测试文件
├── knowledge/                  # 经验笔记
├── pyproject.toml
└── README.md
```

## 直接使用 FFmpeg

如果你熟悉命令行，也可以直接手写 FFmpeg 命令，详见 [FFmpeg 使用速查](tutorial/ffmpeg_usage.md)。

一条命令示例：

```bash
ffmpeg -i input.m4a -codec:a libmp3lame -q:a 2 output.mp3
```

## 注意事项

- 所有转换均为本地处理，不上传任何文件
- 输出目录默认在项目根目录的 `output/` 下
- QQ 音乐解密功能仅供学习和技术参考，请勿用于商业用途
- 如遇加密文件无法解密，请阅读 [解密现状说明](tutorial/qq_music_decrypt_warning.md)

## 依赖

- Python 3.9+
- FFmpeg

无其他 Python 依赖，开箱即用。
