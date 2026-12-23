import board
import digitalio
import time
## USB HID ライブラリのインポート
import usb_hid
## Keyboard ライブラリのインポート
from adafruit_hid.keyboard import Keyboard
## Keycode ライブラリのインポート
from adafruit_hid.keycode import Keycode

## GP16 ピンをデジタルとして設定
out_pin = digitalio.DigitalInOut(board.GP16)
## GP16 ピンを出力モードに設定
out_pin.direction = digitalio.Direction.OUTPUT
## 出力ピンを LOW に設定（初期状態）
out_pin.value = False

## GP15 ピンをデジタルとして設定
in_pin = digitalio.DigitalInOut(board.GP15)
## GP15 ピンを入力モードに設定
in_pin.direction = digitalio.Direction.INPUT
## GP15 ピン向けに内蔵プルアップ抵抗を有効化
in_pin.pull = digitalio.Pull.UP

## HID キーボードの初期化
kbd = Keyboard(usb_hid.devices)

## 押下状態のフラグ
was_pressed = False

## 無限ループ
while True:
    # in_pin.value で入力ピンの状態を取得
    # 入力ピンの状態が True（HIGH） ならタクトスイッチが押されていない
    if in_pin.value == True:
        # 押下状態をリセット
        was_pressed = False
    # 入力ピンの状態が False（LOW） ならタクトスイッチが押されている
    else:
        # まだキー入力を送信していないか確認
        if not was_pressed:
            # キーコード「A」が押されていることを送信
            kbd.press(Keycode.A)
            # すべてのキーが押されていない状態にする
            kbd.release_all()
            # 押下状態を更新
            was_pressed = True
    # 10ミリ秒の待機
    time.sleep(0.01)
