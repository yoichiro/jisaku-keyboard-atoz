// このファイルが1回だけ読み込まれることを保証する
#pragma once

// リセットスイッチのダブルタップでブートローダーモードに入る機能を有効にする
#define RP2040_BOOTLOADER_DOUBLE_TAP_RESET
// ブートローダーモード時に点灯するLEDのピンを指定する
#define RP2040_BOOTLOADER_DOUBLE_TAP_RESET_LED GP25
// ダブルタップと判定する間隔の上限（ミリ秒）を指定する
#define RP2040_BOOTLOADER_DOUBLE_TAP_RESET_TIMEOUT 500U

// 左右のキーボード間の通信を全二重（送信と受信を同時に行う）方式にする
#define SERIAL_USART_FULL_DUPLEX
// 送信に使うピンを指定する
#define SERIAL_USART_TX_PIN GP0
// 受信に使うピンを指定する
#define SERIAL_USART_RX_PIN GP1

// WS2812Bの制御にPIO1を使用する（PIO0との競合を避けるため）
#define WS2812_PIO_USE_PIO1

// 圧電スピーカーが接続されているピンを指定する
#define AUDIO_PIN GP8
// 音声信号の生成に使用するPWMドライバーを指定する
#define AUDIO_PWM_DRIVER PWMD4
// PWMチャンネルを指定する
#define AUDIO_PWM_CHANNEL RP2040_PWM_CHANNEL_A
// 音声機能の初期化時に待ち時間を入れる
#define AUDIO_INIT_DELAY
// キーボード起動時に鳴らすメロディを定義する（C7→C6の「ピコ」という音）
#define STARTUP_SONG SONG(M__NOTE(_C7, 30), M__NOTE(_C6, 30))

// ホールド/タップの判定閾値（ミリ秒）を指定する
#define TAPPING_TERM 130

// USBケーブルの接続を検出してマスター側を判定するためのピンを指定する
#define USB_VBUS_PIN GP24

// 左右どちらのキーボードかを判定するためのピンを指定する
#define SPLIT_HAND_PIN GP22
