# 時間に関する機能（待機や遅延など）を使うためのモジュールを読み込みます。
import time
# Raspberry Pi Picoのピン（LEDなど）を指定するためのモジュールを読み込みます。
import board
# デジタル入出力（LEDのON/OFFなど）を制御するためのモジュールを読み込みます。
import digitalio

# Raspberry Pi Pico本体のLEDを制御するためのオブジェクトを作成します。
led = digitalio.DigitalInOut(board.LED)
# LEDを「出力モード」に設定します（ON/OFFできるようにします）。
led.direction = digitalio.Direction.OUTPUT

# 以降の処理をずっと繰り返します（無限ループ）。
while True:
    # LEDを点灯させます。
    led.value = True
    # 0.5秒間待機します。
    time.sleep(0.5)
    # LEDを消灯させます。
    led.value = False
    # 0.5秒間待機します。
    time.sleep(0.5)
