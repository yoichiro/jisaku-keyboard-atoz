## 必要なモジュールをインポートします
import board
## GPIOを制御するためのモジュールをインポートします
import digitalio
## 時間関連の機能を扱うためのモジュールをインポートします
import time
## USB HIDデバイスを扱うためのモジュールをインポートします
import usb_hid
## キーボード機能に特化したKeyboardクラスをインポートします
from adafruit_hid.keyboard import Keyboard
## キーコードを扱うためのKeycodeクラスをインポートします
from adafruit_hid.keycode import Keycode
## UARTやI2Cなどのバス通信を扱うためのモジュールをインポートします
import busio
## アドレサブルLED（NeoPixel）を制御するためのライブラリをインポートします
import neopixel
## PWM信号を生成するためのモジュールをインポートします
import pwmio

## --- ここから初期設定処理 ---

## --- LEDの設定 ---
## LEDテープのデータピンをGP21に設定します
LED_PIN = board.GP21
## LEDの総数を8個に設定します
NUM_LEDS = 8
## LED の明るさを控えめに設定します（0.0 が消灯、1.0 が最大輝度）
LED_BRIGHTNESS = 0.2
## NeoPixel を初期化します（show() を呼ぶまで色は反映されません）
leds = neopixel.NeoPixel(LED_PIN, NUM_LEDS, brightness=LED_BRIGHTNESS, auto_write=False)

## --- 圧電スピーカーの設定 ---
## 圧電スピーカーを接続したピンをGP19に設定します
SPEAKER_PIN = board.GP19
## PWMOut を初期化します（周波数1Hz（仮）、デューティ比0で無音）
pwm = pwmio.PWMOut(SPEAKER_PIN, frequency=1, duty_cycle=0, variable_frequency=True)

## --- 音階の定義 ---
## キーコードと周波数(Hz)を対応付けます
key_to_freq = {
Keycode.A: 523, # ド (C)
Keycode.B: 587, # レ (D)
Keycode.C: 659, # ミ (E)
Keycode.D: 698, # ファ (F)
Keycode.E: 784, # ソ (G)
Keycode.F: 880, # ラ (A)
Keycode.G: 988, # シ (B)
Keycode.H: 1047, # ド (C)
}

## --- 左右のキーマップをマスター側で一括管理します ---
## 左手側のキーマップを定義します
master_keymap = [
    [Keycode.A, Keycode.B],
    [Keycode.C, Keycode.D]
]
## 右手側のキーマップを定義します
slave_keymap = [
    [Keycode.E, Keycode.F],
    [Keycode.G, Keycode.H]
]

## --- 通信とピンの設定 ---
## UART を初期化します（GP0 がTX、GP1 がRX、タイムアウト10ミリ秒）
uart = busio.UART(board.GP0, board.GP1, baudrate=9600, timeout=0.01)
## 左手側の列ピンを定義します（列ピン1=GP17、列ピン2=GP16）
col_pins = [board.GP17, board.GP16]
## 左手側の行ピンを定義します（行ピン1=GP14、行ピン2=GP15）
row_pins = [board.GP14, board.GP15]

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

## --- 状態を保持する変数の準備 ---
## 前回スキャン時の全キー（左右合計）の押下状態を保持するセットです
last_pressed_keys = set()
## スレーブ（右手側）から受信したキーの位置情報を保持するセットです
slave_locations = set()
## 虹色サイクル用のインデックス
rainbow_cycle_index = 0

## --- LED表示用のヘルパー関数 ---
def wheel(pos):
    # 0-255の入力値を、虹色のRGBカラーに変換します
    pos = 255 - pos
    if pos < 85:
        return (255 - pos * 3, 0, pos * 3)
    if pos < 170:
        pos -= 85
        return (0, pos * 3, 255 - pos * 3)
    pos -= 170
    return (pos * 3, 255 - pos * 3, 0)

## --- ここからメインループ処理 ---
## 無限ループでキーのスキャンと通信を続けます
while True:
    # --- マスター（左手側）のキースキャン ---
    master_locations = set()
    for row_index, row_pin in enumerate(rows):
        row_pin.switch_to_output(value=False)
        for col_index, col_pin in enumerate(cols):
            if not col_pin.value:
                master_locations.add((row_index, col_index))
        row_pin.switch_to_input()

    # --- スレーブ（右手側）からのデータ受信 ---
    if uart.in_waiting > 0:
        num_keys_byte = uart.read(1)
        if num_keys_byte:
            num_keys_from_slave = num_keys_byte[0]
            new_slave_locations = set()
            if num_keys_from_slave > 0:
                locations_data = uart.read(num_keys_from_slave)
                if (locations_data and
                    len(locations_data) == num_keys_from_slave):
                    for location_byte in locations_data:
                        row = location_byte >> 4
                        col = location_byte & 0x0F
                        new_slave_locations.add((row, col))
            slave_locations = new_slave_locations

    # --- 左右の位置情報をキーコードに変換し、統合 ---
    all_pressed_keys = set()
    for r, c in master_locations:
        all_pressed_keys.add(master_keymap[r][c])
    for r, c in slave_locations:
        all_pressed_keys.add(slave_keymap[r][c])

    # --- PCへキーイベントを送信 ---
    newly_pressed = all_pressed_keys - last_pressed_keys
    newly_released = last_pressed_keys - all_pressed_keys

    for keycode in newly_pressed:
        kbd.press(keycode)
        # --- 音を鳴らす処理 ---
        if keycode in key_to_freq:
            pwm.frequency = key_to_freq[keycode] # 周波数を設定
            pwm.duty_cycle = 32768 # デューティ比を50%に設定して音を鳴らす

    for keycode in newly_released:
        kbd.release(keycode)

    # --- 音を止める処理 ---
    # 押されているキーがなくなったら音を止める
    if not all_pressed_keys:
        pwm.duty_cycle = 0 # デューティ比を0にして音を止める

    last_pressed_keys = all_pressed_keys

    # --- LEDの表示処理 ---
    # 虹色サイクルインデックスを更新
    rainbow_cycle_index = (rainbow_cycle_index + 1) % 256

    # 各LEDの色を計算して設定
    for i in range(NUM_LEDS):
        # LEDの位置に応じて虹色の中での位置をずらす
        pixel_index = (i * 256 // NUM_LEDS) + rainbow_cycle_index
        leds[i] = wheel(pixel_index & 255)

    # 設定した色をLEDに反映
    leds.show()

    # CPU負荷を下げるために短い待機時間を入れます
    time.sleep(0.01)
