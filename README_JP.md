# Touhou Basic 3.0

[简体中文](README.md) · [English](README_EN.md) · 日本語

**FANER** が制作した東方風楽曲向けの音源です。メロディ用の64音色と3種類のドラムキットを収録しています。すべてのサンプルを付属の Python コードで合成しています。

[試聴「帰り道」](https://github.com/FanerJian/Touhou-Basic/releases/download/v3.0/On-the-Way-Home.mp3) · [全67音色](https://github.com/FanerJian/Touhou-Basic/releases/download/v3.0/67-Presets.mp3) · [Plus の奏法デモ](https://github.com/FanerJian/Touhou-Basic/releases/download/v3.0/Plus-Techniques.mp3)

## ダウンロード

用途に合わせて、いずれかの版をお選びください。

| 版 | ダウンロード | 特徴 |
|---|---|---|
| Lite · SF2 | [165 MB](https://github.com/FanerJian/Touhou-Basic/releases/download/v3.0/Touhou-Basic-Lite-v3.0.zip) | 全67音色を収録した軽量版 |
| Basic · SF2 | [1.12 GB](https://github.com/FanerJian/Touhou-Basic/releases/download/v3.0/Touhou-Basic-v3.0.zip) | 細かなベロシティレイヤーと独立したアンサンブル声部 |
| Plus · SFZ | [分割1](https://github.com/FanerJian/Touhou-Basic/releases/download/v3.0/Touhou-Basic-Plus-v3.0.zip.001) · [分割2](https://github.com/FanerJian/Touhou-Basic/releases/download/v3.0/Touhou-Basic-Plus-v3.0.zip.002) · [分割3](https://github.com/FanerJian/Touhou-Basic/releases/download/v3.0/Touhou-Basic-Plus-v3.0.zip.003) | 合計2.45 GB。ラウンドロビン、キースイッチ、ペダル共鳴、ソロのレガートに対応 |

Plus は3ファイルとも名前を変えずに同じフォルダーに置き、7-Zip で `.zip.001` を開いて展開してください。ZIP ファイルが出力された場合は、もう一度展開してください。SFZ ファイルと Samples フォルダーの位置関係は変えないでください。

## 使い方

- SF2 版ではプレーヤーに音源を読み込み、[On-the-Way-Home.mid](On-the-Way-Home.mid) を再生してください。メロディはバンク 0、ドラムはバンク 128 で通常は MIDI 10 チャンネルを使います。プログラムチェンジを有効にしてください。GM 音色は一部のみ収録しています。
- Plus 版では sfizz に `KS-Trumpets.sfz` を読み込んで [KS-Trumpets.mid](Examples/KS-Trumpets.mid) を再生します。MIDI ノート番号 12～21 で10種類のトランペットを切り替えられます。[Examples](Examples) 内の各 MIDI は同名の SFZ に対応しています。
- [67-Presets.mid](67-Presets.mid) は4秒ごとに音色を切り替えます。[音色一覧](音色表.md) にはプログラム番号とファイル名を記載しています。

## ビルド

Python 3.12 で `python -m pip install -r requirements.txt` を実行し、続いて `python -B src/build.py --format all` を実行してください。個別に生成するには `all` を `lite`、`full`、`plus` のいずれかに変更します。出力先は `rebuilt` です。

[リリース](https://github.com/FanerJian/Touhou-Basic/releases/tag/v3.0) · [ソースコードと MIDI](https://github.com/FanerJian/Touhou-Basic/releases/download/v3.0/Touhou-Basic-Source-v3.0.zip) · [SHA-256](https://github.com/FanerJian/Touhou-Basic/releases/download/v3.0/SHA256SUMS.txt)

## クレジット

Touhou Basic 3.0 · FANER · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

音源、合成サンプル、ソースコード、マニュアル、付属のオリジナル MIDI に[同じライセンス](LICENSE.txt)が適用されます。利用時は作者名を明記し、改変した場合はその旨を記載してください。東方 Project の非公式二次創作です。公式の録音や市販音源のサンプルは使用していません。
