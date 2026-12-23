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

## --- ここから初期設定処理 ---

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

## --- ここからメインループ処理 ---
## 無限ループでキーのスキャンと通信を続けます
while True:
    # --- マスター（左手側）のキースキャン ---
    # マスター側で押されているキーの位置(行, 列)を保持します
    master_locations = set()
    # 行を順番にスキャンします
    for row_index, row_pin in enumerate(rows):
        # 現在の行を出力の LOW にします
        row_pin.switch_to_output(value=False)
        # 列を順番にスキャンします
        for col_index, col_pin in enumerate(cols):
            # 列がLOWになっていれば、その位置のキーが押されています
            if not col_pin.value:
                # 押されているキーの位置をセットに追加します
                master_locations.add((row_index, col_index))
        # スキャンが終わったので行を入力に戻します
        row_pin.switch_to_input()

    # --- スレーブ（右手側）からのデータ受信 ---
    # UARTに受信データがあるか確認します
    if uart.in_waiting > 0:
        # 最初にキーの数を1バイト読み込みます
        num_keys_byte = uart.read(1)
        if num_keys_byte:
            num_keys_from_slave = num_keys_byte[0]
            # 新しい位置情報セットを準備します
            new_slave_locations = set()
            if num_keys_from_slave > 0:
                # キーの位置情報データをまとめて読み込みます
                locations_data = uart.read(num_keys_from_slave)
                # 期待通りのバイト数を受信できたか確認します
                if (locations_data and
                    len(locations_data) == num_keys_from_slave):
                    for location_byte in locations_data:
                        # 1バイトのデータから行と列の情報を復元します
                        # 上位4ビットが行番号、下位4ビットが列番号です
                        row = location_byte >> 4
                        col = location_byte & 0x0F
                        new_slave_locations.add((row, col))
            # スレーブ側の位置情報を更新します
            slave_locations = new_slave_locations

    # --- 左右の位置情報をキーコードに変換し、統合 ---
    # 現在押されているすべてのキーコードを保持するためのセットを準備します
    all_pressed_keys = set()
    # マスター側の押下位置をキーコードに変換してセットに追加します
    for r, c in master_locations:
        # 位置(r, c) のキーコードをキーマップから取得して追加します
        all_pressed_keys.add(master_keymap[r][c])
    # スレーブ側の押下位置をキーコードに変換してセットに追加します
    for r, c in slave_locations:
        # 位置(r, c) のキーコードをキーマップから取得して追加します
        all_pressed_keys.add(slave_keymap[r][c])

    # --- PCへキーイベントを送信 ---
    # 前回と比べて、新しく押されたキーを検出します
    newly_pressed = all_pressed_keys - last_pressed_keys
    # 前回と比べて、新しく離されたキーを検出します
    newly_released = last_pressed_keys - all_pressed_keys

    # 新しく押された各キーについて、PCにpressイベントを送信します
    for keycode in newly_pressed:
        # PCにキーが押されたことを伝えます
        kbd.press(keycode)
    # 新しく離された各キーについて、PCにreleaseイベントを送信します
    for keycode in newly_released:
        # PCにキーが離されたことを伝えます
        kbd.release(keycode)

    # 現在のキー状態を「前回の状態」として保存し、次のループに備えます
    last_pressed_keys = all_pressed_keys

    # 0.01秒（10ミリ秒）待機して、次のスキャンに備えます
    time.sleep(0.01)