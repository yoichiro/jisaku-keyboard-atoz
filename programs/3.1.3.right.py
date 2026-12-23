## 必要なモジュールをインポートします
import board
## GPIOを制御するためのモジュールをインポートします
import digitalio
## 時間関連の機能を扱うためのモジュールをインポートします
import time
## UARTやI2Cなどのバス通信を扱うためのモジュールをインポートします
import busio

## --- ここから初期設定処理 ---

## UART通信を初期化します（GP0がTX、GP1がRX）
uart = busio.UART(board.GP0, board.GP1, baudrate=9600)
## 右手側の列ピンを定義します（列ピン1=GP17、列ピン2=GP16）
col_pins = [board.GP17, board.GP16]
## 右手側の行ピンを定義します（行ピン1=GP14、行ピン2=GP15）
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

## 前回スキャン時のキーの位置情報を保持するセットです
last_locations = set()

## --- ここからメインループ処理 ---

## 無限ループでキーのスキャンと通信を続けます
while True:
    # 現在スキャンしているキーの押下位置(行, 列)を保持するセットです
    pressed_locations = set()
    # 行を順番にスキャンします
    for row_index, row_pin in enumerate(rows):
        # 現在の行を出力の LOW にします
        row_pin.switch_to_output(value=False)
        # 列を順番にスキャンします
        for col_index, col_pin in enumerate(cols):
            # 列がLOWになっていれば、その位置のキーが押されています
            if not col_pin.value:
                # 押されているキーの位置をセットに追加します
                pressed_locations.add((row_index, col_index))
        # スキャンが終わったので行を入力に戻します
        row_pin.switch_to_input()

    # 前回のスキャン状態から変化があった場合のみ、マスターに情報を送信します
    if pressed_locations != last_locations:
        # 押されているキーの数を取得します
        num_keys = len(pressed_locations)
        # 送信するデータを作成します。最初の1バイトはキーの数です。
        data_to_send = bytearray([num_keys])
        # 各キーの位置情報を1バイトに圧縮して追加します
        for r, c in pressed_locations:
            # 上位4ビットに行番号、下位4ビットに列番号を格納します
            location_byte = (r << 4) | c
            data_to_send.append(location_byte)

        # UART経由でマスターにデータを送信します
        uart.write(data_to_send)
        # 現在の位置情報を「前回の情報」として保存します
        last_locations = pressed_locations

    # 10ミリ秒待機します
    time.sleep(0.01)