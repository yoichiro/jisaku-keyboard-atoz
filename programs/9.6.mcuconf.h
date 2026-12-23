// このファイルが1回だけ読み込まれることを保証する
#pragma once

// デフォルトのMCU設定を読み込む
#include_next <mcuconf.h>

// UART0 のSIO ドライバーを有効にする（vendor ドライバーでは不要）
#undef RP_SIO_USE_UART0
#define RP_SIO_USE_UART0 TRUE
// UART1は使用しないため無効にする
#undef RP_SIO_USE_UART1
#define RP_SIO_USE_UART1 FALSE

// 圧電スピーカーの音声出力に使うPWM4を有効にする
#undef RP_PWM_USE_PWM4
#define RP_PWM_USE_PWM4 TRUE