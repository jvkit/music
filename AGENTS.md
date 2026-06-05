# QQ音乐 MP3 批量转换项目

## 目标
将会员下载的 QQ 音乐加密文件（.mflac/.mgg/.qmc*）批量解密并转码为 MP3。

## 方案
A路线：下载加密文件 → 解密还原 → FFmpeg 转码 MP3

## 目录结构
```
project/
├── src/           # 自动化脚本
├── tools/         # 解密工具（用户自行下载）
├── output/        # 最终 MP3 输出
├── knowledge/     # 经验笔记
└── tutorial/      # 使用教学
```

## 依赖
- Python 3.9+
- FFmpeg（用于转码）
- unlock-music CLI 或 qmc2-decoder（用于解密）

## 支持的加密格式
- .mflac / .mflac0 / .mflac1 → 解密为 .flac
- .mgg / .mgg0 / .mgg1 → 解密为 .ogg
- .qmcflac → 解密为 .flac
- .qmc0 / .qmc3 → 解密为 .mp3
