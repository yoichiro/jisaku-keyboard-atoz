// このファイルが1回だけ読み込まれることを保証する
#pragma once

// SIO ドライバーを有効にする（vendor ドライバーでは不要だが害はない）
#define HAL_USE_SIO TRUE
// 圧電スピーカーの音声出力に必要なPWMドライバーを有効にする
#define HAL_USE_PWM TRUE

// デフォルトのHAL設定を読み込み、上記の設定で上書きする
#include_next <halconf.h>
