# Touhou Basic 3.0

简体中文 · [English](README_EN.md) · [日本語](README_JP.md)

**FANER** 制作的东方同人编曲音源。64 个旋律预设，3 套鼓组，提供单文件 SoundFont 和可切换奏法的 SFZ 版。所有采样均由仓库中的 Python 程序合成。

[试听《回家路上》](https://github.com/FanerJian/Touhou-Basic/releases/download/v3.0/On-the-Way-Home.mp3) · [67 个预设巡听](https://github.com/FanerJian/Touhou-Basic/releases/download/v3.0/67-Presets.mp3) · [Plus 技法演示](https://github.com/FanerJian/Touhou-Basic/releases/download/v3.0/Plus-Techniques.mp3) · [完整音色表](音色表.md)

## 下载

只需选择一种版本。三个版本都附带源码、说明和 MIDI 示例。首次使用建议从 Lite 开始。

| 版本 | 下载 | 适合 |
|---|---|---|
| Lite · SF2 | [165 MB](https://github.com/FanerJian/Touhou-Basic/releases/download/v3.0/Touhou-Basic-Lite-v3.0.zip) | 快速试听、低内存设备 |
| Basic · SF2 | [1.12 GB](https://github.com/FanerJian/Touhou-Basic/releases/download/v3.0/Touhou-Basic-v3.0.zip) | 多轨 MIDI、完整力度层和独立声场 |
| Plus · SFZ | [第 1 卷](https://github.com/FanerJian/Touhou-Basic/releases/download/v3.0/Touhou-Basic-Plus-v3.0.zip.001) · [第 2 卷](https://github.com/FanerJian/Touhou-Basic/releases/download/v3.0/Touhou-Basic-Plus-v3.0.zip.002) · [第 3 卷](https://github.com/FanerJian/Touhou-Basic/releases/download/v3.0/Touhou-Basic-Plus-v3.0.zip.003) | 共 2.45 GB，独奏连奏、轮替、踏板与按键切换 |

**Plus 解压方法**　将三个分卷原名保存到同一文件夹，用 7-Zip 打开 `Touhou-Basic-Plus-v3.0.zip.001` 并解压。如果得到一个完整 ZIP，再解压一次。移动音源时请一并保留 `Samples` 目录。

[发行页](https://github.com/FanerJian/Touhou-Basic/releases/tag/v3.0) · [仅下载源码与示例](https://github.com/FanerJian/Touhou-Basic/releases/download/v3.0/Touhou-Basic-Source-v3.0.zip) · [SHA-256 校验值](https://github.com/FanerJian/Touhou-Basic/releases/download/v3.0/SHA256SUMS.txt)

## 从一段旋律开始

- **SF2**　解压后载入 `.sf2`，打开 [On-the-Way-Home.mid](On-the-Way-Home.mid)。旋律用 Bank 0，鼓组用 Bank 128，通常位于 MIDI 第 10 通道。保留曲中的程序切换。
- **Plus**　在 sfizz 中载入 `KS-Trumpets.sfz`，播放 [KS-Trumpets.mid](Examples/KS-Trumpets.mid)。每两秒切换一种小号。MIDI 键号 12 至 21 分别触发十种奏法。
- **选择音色**　[67-Presets.mid](67-Presets.mid) 每四秒切换一个预设。程序号 56 为独奏小号，64 为复古小号，65 为辉煌小号，66 为温暖小号。

[使用手册](GUIDE.md) 包含力度层、控制器、演奏方法与构建说明。音色库保留 2.0 的所有 48 组 Bank 和程序号，只覆盖部分 GM 编号。

## 从源码生成音源

在 Python 3.12 环境中执行以下命令。只使用成品无需安装 Python。

```sh
python -m pip install -r requirements.txt
python -B src/build.py --format all
```

输出目录为 `rebuilt`。单独构建时可把 `all` 换为 `full`、`lite` 或 `plus`。使用 `--output` 另选空目录。

## 署名

Touhou Basic 3.0 · FANER · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

音源、合成采样、源码、说明与随附的原创 MIDI 采用同一许可。修改后请注明改动。独立同人项目，与东方 Project 官方无隶属关系。未使用官方录音或商业音源采样。

[署名示例](署名说明.txt) · [许可全文](LICENSE.txt)
