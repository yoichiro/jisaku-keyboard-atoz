## ボードのピン定義を扱うためのモジュールをインポートします
import board
## デジタルI/Oを制御するためのモジュールをインポートします
import digitalio
## 処理を一時停止させるためのtimeモジュールをインポートします
import time
## USB HIDデバイスを扱うためのモジュールをインポートします
import usb_hid
## キーボード機能に特化したKeyboardクラスをインポートします
from adafruit_hid.keyboard import Keyboard
## キーコードを扱うためのKeycodeクラスをインポートします
from adafruit_hid.keycode import Keycode

## ここから初期設定処理

## 列に対応するピンのリストを定義します（列ピン1=GP17、列ピン2=GP16）
col_pins = [board.GP17, board.GP16]
## 行に対応するピンのリストを定義します（行ピン1=GP14、行ピン2=GP15）
row_pins = [board.GP14, board.GP15]

## 各キーに対応するキーコードを2次元配列（マトリクス）で定義します
## たとえば、1行目の1番目のキーは’A’、2番目のキーは’B’ に対応します
keymap = [
    [Keycode.A, Keycode.B],
    [Keycode.C, Keycode.D]
]

## デジタル入力として設定した列ピンのリストを準備します
cols = []
## col_pinsリストの各ピンに対してループ処理を行います
for pin in col_pins:
    # ピンをデジタルI/Oオブジェクトとして初期化します
    gpio = digitalio.DigitalInOut(pin)
    # ピンの方向を入力に設定します
    gpio.direction = digitalio.Direction.INPUT
    # ピンの内部プルアップ抵抗を有効にします
    gpio.pull = digitalio.Pull.UP
    # 設定したピンオブジェクトをcolsリストに追加します
    cols.append(gpio)

## 行ピンのリストを準備します
rows = []
## row_pinsリストの各ピンに対してループ処理を行います
for pin in row_pins:
    # ピンをデジタルI/Oオブジェクトとして初期化します
    gpio = digitalio.DigitalInOut(pin)
    # スキャンしていない行ピンは入力にしておきます
    gpio.switch_to_input()
    # 設定したピンオブジェクトをrowsリストに追加します
    rows.append(gpio)

## PCにキーボードとして認識させるためのKeyboardオブジェクトを初期化します
kbd = Keyboard(usb_hid.devices)

## 前回のスキャンで押されていたキーを保持するためのセットを準備します
last_pressed_keys = set()

## ここからキースキャン処理

## 無限ループでキーのスキャンを続けます
while True:
    # 現在のスキャンで押されているキーを保持するためのセットを準備します
    pressed_keys = set()
    # 現在のスキャン対象の行を示すインデックス（0から始まる）でループします
    for row_index, row_pin in enumerate(rows):
        # 現在の行ピンを出力の LOW にして、スキャンを開始します
        row_pin.switch_to_output(value=False)
        # 現在のスキャン対象の列を示すインデックス（0から始まる）でループします
        for col_index, col_pin in enumerate(cols):
            # 列ピンがLOW（押されている）かどうかをチェックします
            if not col_pin.value:
                # 対応するキーコードをセットに追加します
                pressed_keys.add(keymap[row_index][col_index])
        # スキャンが終わったので、行ピンを入力に戻します
        row_pin.switch_to_input()

    # 新しく押されたキー（今回だけ押されているキー）を求めます
    newly_pressed = pressed_keys - last_pressed_keys
    # 新しく離されたキー（前回のセットにはあり、現在のセットにはない）を見つけます
    newly_released = last_pressed_keys - pressed_keys

    # 新しく押された各キーに対してpressイベントを送信します
    for keycode in newly_pressed:
        kbd.press(keycode)

    # 新しく離された各キーに対してreleaseイベントを送信します
    for keycode in newly_released:
        kbd.release(keycode)

    # 現在のキーの状態を次回のスキャンのために保存します
    last_pressed_keys = pressed_keys

    # 0.01秒（10ミリ秒）待機して、次のスキャンに備えます
    time.sleep(0.01)
