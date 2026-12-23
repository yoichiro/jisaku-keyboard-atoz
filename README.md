# 自作キーボード AtoZ サンプルファイル

翔泳社から出版される書籍「自作キーボード AtoZ」に掲載されているプログラムコード、KiCadのプロジェクト、プレートの図などのファイルを格納したリポジトリです。

- 書籍(Amazon): https://www.amazon.co.jp/dp/4798193062

## ディレクトリ構成

| ディレクトリ | 内容 |
| --- | --- |
| [`programs/`](programs) | 書籍に掲載されているプログラムコード |
| [`kicad/`](kicad) | キーボード「Lunakey Pico」のKiCadプロジェクト |
| [`layout/`](layout) | Lunakey Picoのキーレイアウト図 |
| [`plate/`](plate) | Lunakey Picoのプレートの図 |

## programs/

書籍に掲載されているプログラムコードです。ファイル名の先頭の数字は、そのコードが掲載されている書籍内の章・節の番号に対応しています。

| ファイル | 種類 |
| --- | --- |
| `2.2.py` / `2.2.score.py` | Python |
| `2.2.led.py` | CircuitPython |
| `2.3.4.py` | CircuitPython |
| `2.4.3.py` | CircuitPython |
| `3.1.3.py` / `3.1.3.left.py` / `3.1.3.right.py` | CircuitPython(左右分割キーボードの左手側・右手側) |
| `3.2.4.py` | CircuitPython |
| `3.3.4.py` | CircuitPython |
| `9.6.config.h` / `9.6.halconf.h` / `9.6.mcuconf.h` | QMK Firmwareの設定ファイル |

CircuitPythonのプログラムはRaspberry Pi Picoで動作させることを想定しており、キーボードとして動作するものは [Adafruit HID ライブラリ](https://github.com/adafruit/Adafruit_CircuitPython_HID)(`adafruit_hid`)を使用します。

## kicad/

Lunakey Picoの回路図と基板のKiCadプロジェクトです。KiCad 10で作成されています。

| ファイル | 内容 |
| --- | --- |
| `lunakey_pico.kicad_pro` | プロジェクトファイル |
| `lunakey_pico.kicad_sch` | 回路図 |
| `lunakey_pico.kicad_pcb` | 基板(PCB) |

## layout/

| ファイル | 内容 |
| --- | --- |
| `lunakey-pico-key-layout.svg` | キーレイアウト図(SVG) |

## plate/

| ファイル | 内容 |
| --- | --- |
| `lunakey_pico_plates.svg` | プレートの図(SVG) |
