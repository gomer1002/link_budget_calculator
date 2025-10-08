import numpy as np

"""
# Документация для скрипта link_budget_ascii.py

## Общее описание
Скрипт рассчитывает бюджет связи (link budget) для двустороннего радиоканала: Downlink (880 МГц) и Uplink (2130 МГц). Он учитывает мощности передатчиков (SDR), усилители, потери (FSPL, FSPL_self, фильтры), шумовую фигуру (NF) и рассчитывает принятые мощности (P_rx, P_rx_filter), интерференцию (I), SNR, SINR, шумовую полку усилителей. Поддерживает режимы задания потерь вручную или расчёт по расстоянию. Выводит параметры и результаты в консоль, опционально формулы и ASCII-схему.

## Как работает
1. Входные параметры: Задаются мощности SDR, усиление (Ku), частоты, потери (FSPL, FSPL_self, L_pass, L_stop), полоса (B), NF, чувствительность приёмника и порог SINR.
2. Расчёты:
   - RF Pout (мощность на антенне): SDR_Pout + Ku - L_tx.
   - Шумовая полка усилителя (без сигнала): -174 + 10*log10(B*1e6) + NF + Ku.
   - FSPL/FSPL_self: Рассчитываются по расстоянию (d_km, d_self) или задаются вручную.
   - P_rx_filter: RF Pout + G_t - FSPL + G_r (мощность после канала).
   - P_rx: P_rx_filter - L_rx - L_pass (мощность в приёмнике).
   - I: Мощность интерференции от обратного канала после FSPL_self и L_stop.
   - SNR: P_rx - N (N = шумовая полка системы).
   - SINR: 10 * log10(S / (N + I)), где S, N, I — в мВт.
3. Вывод: Параметры, результаты для Downlink/Uplink (P_rx_filter, P_rx, разница мощностей, SNR, SINR, оценки связи).
4. Опции: Флаги для вывода формул, схемы, отображения каналов.

## Параметры (изменяемые)
- f_down_MHz, f_up_MHz: Частоты каналов (МГц).
- SDR_Pout_down_dBm, SDR_Pout_up_dBm: Выходная мощность SDR (дБм).
- Ku_down_dB, Ku_up_dB: Усиление усилителей (дБ).
- use_fspl: True — задавать FSPL вручную; False — расчёт по d_km.
- d_km: Расстояние между устройствами (км).
- FSPL_down_dB, FSPL_up_dB: Потери распространения (дБ, для use_fspl=True).
- use_fspl_self: True — задавать FSPL_self вручную; False — расчёт по d_self.
- d_self_down_m, d_self_up_m: Расстояние между антеннами на устройстве (м).
- FSPL_self_down_dB, FSPL_self_up_dB: Потери самоинтерференции (дБ, для use_fspl_self=True).
- G_t_dBi, G_r_dBi: Усиление антенн Tx/Rx (дБи).
- L_tx_dB, L_rx_dB: Потери в Tx/Rx трактах (дБ).
- B_MHz: Полоса сигнала (МГц).
- NF_dB: Шумовая фигура (дБ).
- rx_sensitivity_dBm: Чувствительность приёмника (дБм).
- threshold_SINR_dB: Порог SINR для связи (дБ).
- L_pass_down_dB, L_stop_down_dB: Потери фильтра Downlink (дБ).
- L_pass_up_dB, L_stop_up_dB: Потери фильтра Uplink (дБ).
- draw_formulas: True — выводить формулы; False — нет.
- draw_scheme: True — выводить ASCII-схему; False — нет.
- display_downlink, display_uplink: True — отображать канал; False — нет.

## Использование
1. Запуск: python link_budget_ascii.py
2. Изменение параметров: Отредактируйте значения в разделе "# Параметры (изменяемые)".
3. Режимы:
   - Установите use_fspl = True и задайте FSPL для ручного ввода потерь.
   - Установите use_fspl_self = True и задайте FSPL_self для ручного ввода самоинтерференции.
4. Вывод:
   - Параметры: Режимы, FSPL, шумовая полка, фильтры и т.д.
   - Downlink/Uplink: FSPL, P_rx_filter, P_rx (на двух частотах), разница мощностей, SNR, SINR, оценки связи.
   - Опционально: Формулы и ASCII-схема (если флаги True).
5. Рекомендации: Для анализа изменяйте флаги draw_formulas, draw_scheme, display_downlink, display_uplink. Для обрыва связи проверьте шумовую полку усилителя (P_noise_out) и интерференцию (I).
"""


###
# ORIGINAL
# ###
# # Параметры (изменяемые)
# SDR_Pout_down_dBm = -32.52  # Выходная мощность SDR для downlink, дБм
# SDR_Pout_up_dBm = -16.4  # Выходная мощность SDR для uplink, дБм
# Ku_down_dB = 64.15  # Коэффициент усиления усилителя для downlink, дБ
# Ku_up_dB = 47.4  # Коэффициент усиления усилителя для uplink, дБ
# f_down_MHz = 880.0  # Частота downlink, МГц
# f_up_MHz = 2130.0  # Частота uplink, МГц
# use_fspl = (
#     True  # True: использовать FSPL_down_dB и FSPL_up_dB; False: использовать d_km
# )
# d_km = 5.0  # Расстояние между устройствами, км (если use_fspl = False)
# FSPL_down_dB = 6.0  # FSPL для downlink, дБ (если use_fspl = True)
# FSPL_up_dB = 110.0  # FSPL для uplink, дБ (если use_fspl = True)
# d_self_down_m = 0.1  # Расстояние между Tx и Rx антеннами для downlink (устройство B), м
# d_self_up_m = 0.1  # Расстояние между Tx и Rx антеннами для uplink (устройство A), м
# G_t_dBi = 2.0  # Усиление Tx антенны, дБи
# G_r_dBi = 2.0  # Усиление Rx антенны, дБи
# L_tx_dB = 1.0  # Дополнительные потери в Tx тракте, дБ
# L_rx_dB = 1.0  # Дополнительные потери в Rx тракте, дБ (без фильтров)
# B_MHz = 15.0  # Полоса сигнала, МГц
# NF_dB = 5.0  # Шумовая фигура, дБ
# rx_sensitivity_dBm = -96.0  # Чувствительность приёмника, дБм
# threshold_SINR_dB = 3.0  # Пороговый SINR, дБ (ниже — связь невозможна)

# # Фильтры downlink (для B Rx: ФНЧ с срезом 1 ГГц)
# L_pass_down_dB = 1.0  # Ослабление в полосе пропускания для downlink
# L_stop_down_dB = 37.0  # Ослабление в полосе заграждения для интерференции от 2130 МГц

# # Фильтры uplink (для A Rx: ФВЧ с срезом 2 ГГц)
# L_pass_up_dB = 3.0  # Ослабление в полосе пропускания для uplink
# L_stop_up_dB = 67.0  # Ослабление в полосе заграждения для интерференции от 880 МГц
# Параметры (изменяемые)
f_down_MHz = 880.0  # Частота downlink, МГц
f_up_MHz = 2130.0  # Частота uplink, МГц
SDR_Pout_down_dBm = -32.2  # Выходная мощность SDR для downlink, дБм
Ku_down_dB = 0.0  # Коэффициент усиления усилителя для downlink, дБ
SDR_Pout_up_dBm = -40.53  # Выходная мощность SDR для uplink, дБм
Ku_up_dB = 41.13  # Коэффициент усиления усилителя для uplink, дБ
use_fspl = (
    True  # True: использовать FSPL_down_dB и FSPL_up_dB; False: использовать d_km
)
d_km = 5.0  # Расстояние между устройствами, км (если use_fspl = False)
FSPL_down_dB = 63.18  # FSPL для downlink, дБ (если use_fspl = True)
FSPL_up_dB = 110.0  # FSPL для uplink, дБ (если use_fspl = True)
use_fspl_self = True  # True: использовать FSPL_self_down_dB и FSPL_self_up_dB; False: использовать d_self
d_self_down_m = 0.1  # Расстояние между Tx и Rx антеннами для downlink (устройство B), м
d_self_up_m = 0.1  # Расстояние между Tx и Rx антеннами для uplink (устройство A), м
FSPL_self_down_dB = 6.12  # FSPL_self для downlink, дБ (если use_fspl_self = True)
FSPL_self_up_dB = 50.0  # FSPL_self для uplink, дБ (если use_fspl_self = True)
G_t_dBi = 0.0  # Усиление Tx антенны, дБи
G_r_dBi = 0.0  # Усиление Rx антенны, дБи
L_tx_dB = 0.0  # Дополнительные потери в Tx тракте, дБ
L_rx_dB = 0.0  # Дополнительные потери в Rx тракте, дБ (без фильтров)
B_MHz = 15.0  # Полоса сигнала, МГц
NF_dB = 5.0  # Шумовая фигура, дБ
rx_sensitivity_dBm = -96.58  # Чувствительность приёмника, дБм
threshold_SINR_dB = 0.5  # Пороговый SINR, дБ (ниже — связь невозможна)

# Фильтры downlink (для B Rx: ФНЧ с срезом 1 ГГц)
L_pass_down_dB = 1.2  # Ослабление в полосе пропускания для downlink
L_stop_down_dB = (
    45.53 * 2
)  # Ослабление в полосе заграждения для интерференции от 2130 МГц

# Фильтры uplink (для A Rx: ФВЧ с срезом 2 ГГц)
L_pass_up_dB = 3.0  # Ослабление в полосе пропускания для uplink
L_stop_up_dB = 67.0  # Ослабление в полосе заграждения для интерференции от 880 МГц

draw_formulas = False  # True: рисовать формулы; False: не рисовать
draw_scheme = True  # True: рисовать схему; False: не рисовать
display_downlink = True  # True: отображать downlink; False: не отображать
display_uplink = True  # True: отображать uplink; False: не отображать

# Константы
c = 3e8  # Скорость света, м/с


# Функция для FSPL (дБ)
def fspl_dB(f_MHz, d_km):
    return 32.45 + 20 * np.log10(f_MHz) + 20 * np.log10(d_km)


# Функция для расчёта d_km из FSPL
def d_km_from_fspl(FSPL_dB, f_MHz):
    if FSPL_dB <= 32.45 + 20 * np.log10(f_MHz):
        return 0.0  # Минимальное расстояние, если FSPL слишком мал
    return 10 ** ((FSPL_dB - 32.45 - 20 * np.log10(f_MHz)) / 20)


# Функция для FSPL_self (между антеннами на устройстве, дБ)
def fspl_self_dB(f_Hz, d_m):
    lambda_m = c / f_Hz
    return 20 * np.log10(4 * np.pi * d_m / lambda_m)  # Far-field approximation


# Расчёт RF Pout (мощность на антенне)
P_tx_down_dBm = SDR_Pout_down_dBm + Ku_down_dB - L_tx_dB
P_tx_up_dBm = SDR_Pout_up_dBm + Ku_up_dB - L_tx_dB

# Уровень шума N (дБм)
N_dBm = -174 + 10 * np.log10(B_MHz * 1e6) + NF_dB

# Шумовая полка усилителей (без входного сигнала)
P_noise_out_down_dBm = -174 + 10 * np.log10(B_MHz * 1e6) + NF_dB + Ku_down_dB
P_noise_out_up_dBm = -174 + 10 * np.log10(B_MHz * 1e6) + NF_dB + Ku_up_dB

# Расчёт FSPL или дистанции в зависимости от режима
if use_fspl:
    d_km_down = d_km_from_fspl(FSPL_down_dB, f_down_MHz)
    d_km_up = d_km_from_fspl(FSPL_up_dB, f_up_MHz)
else:
    FSPL_down_dB = fspl_dB(f_down_MHz, d_km)
    FSPL_up_dB = fspl_dB(f_up_MHz, d_km)
    d_km_down = d_km
    d_km_up = d_km

# Расчёт FSPL_self в зависимости от режима
if use_fspl_self:
    # Используем заданные значения FSPL_self
    pass
else:
    FSPL_self_down_dB = fspl_self_dB(f_up_MHz * 1e6, d_self_down_m)
    FSPL_self_up_dB = fspl_self_dB(f_down_MHz * 1e6, d_self_up_m)

# Расчёт для downlink (880 МГц)
P_rx_filter_down_dBm = P_tx_down_dBm + G_t_dBi - FSPL_down_dB + G_r_dBi
P_rx_down_dBm = P_rx_filter_down_dBm - L_rx_dB - L_pass_down_dB
SNR_down_dB = P_rx_down_dBm - N_dBm

# Самоинтерференция для downlink (на B: от локального Tx 2130 МГц)
f_interf_down_Hz = f_up_MHz * 1e6
I_down_dBm = (
    SDR_Pout_up_dBm
    + Ku_up_dB
    - L_tx_dB
    + G_t_dBi
    - FSPL_self_down_dB
    + G_r_dBi
    - L_stop_down_dB
)

# SINR_down (линейный для точности)
S_lin = 10 ** (P_rx_down_dBm / 10)
N_lin = 10 ** (N_dBm / 10)
I_lin = 10 ** (I_down_dBm / 10)
SINR_down_dB = 10 * np.log10(S_lin / (N_lin + I_lin))

# Расчёт для uplink (2130 МГц)
P_rx_filter_up_dBm = P_tx_up_dBm + G_t_dBi - FSPL_up_dB + G_r_dBi
P_rx_up_dBm = P_rx_filter_up_dBm - L_rx_dB - L_pass_up_dB
SNR_up_dB = P_rx_up_dBm - N_dBm

# Самоинтерференция для uplink (на A: от локального Tx 880 МГц)
f_interf_up_Hz = f_down_MHz * 1e6
I_up_dBm = (
    SDR_Pout_down_dBm
    + Ku_down_dB
    - L_tx_dB
    + G_t_dBi
    - FSPL_self_up_dB
    + G_r_dBi
    - L_stop_up_dB
)

# SINR_up
S_lin_up = 10 ** (P_rx_up_dBm / 10)
I_lin_up = 10 ** (I_up_dBm / 10)
SINR_up_dB = 10 * np.log10(S_lin_up / (N_lin + I_lin_up))

# Вывод результатов
print("=== Параметры ===")
print(f"Режим FSPL: {'FSPL задан вручную' if use_fspl else 'Расстояние задано'}")
print(
    f"Режим FSPL_self: {'FSPL_self задан вручную' if use_fspl_self else 'Расстояние задано'}"
)
if use_fspl:
    print(f"FSPL downlink: {FSPL_down_dB:.2f} дБ (расстояние: {d_km_down:.2f} км)")
    print(f"FSPL uplink: {FSPL_up_dB:.2f} дБ (расстояние: {d_km_up:.2f} км)")
else:
    print(f"Расстояние между передатчиками d: {d_km} км")
if use_fspl_self:
    print(f"FSPL_self downlink: {FSPL_self_down_dB:.2f} дБ")
    print(f"FSPL_self uplink: {FSPL_self_up_dB:.2f} дБ")
else:
    print(f"Расстояние между антеннами (downlink): {d_self_down_m} м")
    print(f"Расстояние между антеннами (uplink): {d_self_up_m} м")
print(f"FSPL_self downlink: {FSPL_self_down_dB:.2f} дБ")
print(f"FSPL_self uplink: {FSPL_self_up_dB:.2f} дБ")
print(f"Шумовая полка (Downlink усилитель): {P_noise_out_down_dBm:.2f} дБм")
print(f"Шумовая полка (Uplink усилитель): {P_noise_out_up_dBm:.2f} дБм")
print(f"Полоса B: {B_MHz} МГц")
print(f"NF: {NF_dB} дБ")
print(f"Чувствительность приёмника: {rx_sensitivity_dBm} дБм")
print(f"Пороговый SINR: {threshold_SINR_dB} дБ")
print(
    f"Фильтр downlink: ФНЧ (срез 1 ГГц), L_pass={L_pass_down_dB} дБ, L_stop={L_stop_down_dB} дБ"
)
print(
    f"Фильтр uplink: ФВЧ (срез 2 ГГц), L_pass={L_pass_up_dB} дБ, L_stop={L_stop_up_dB} дБ"
)

if display_downlink:
    print(f"\n=== Downlink ({f_down_MHz} МГц) ===")
    print(f"FSPL:\t{FSPL_down_dB:.2f}\tдБ")
    print(f"FSPL_self:\t{FSPL_self_down_dB:.2f}\tдБ")
    print(f"P_noise_out (усилитель):\t{P_noise_out_down_dBm:.2f}\tдБм")
    print(f"P_rx_filter:\t{P_rx_filter_down_dBm:.2f}\tдБм (мощность на входе фильтра)")
    print(f"P_rx (880 МГц):\t{P_rx_down_dBm:.2f}\tдБм (полезный сигнал)")
    print(f"P_rx (2130 МГц):\t{I_down_dBm:.2f}\tдБм (интерференция)")
    print(f"Разница мощностей:\t{P_rx_down_dBm - I_down_dBm:.2f}\tдБ")
    print(
        f"Чувствительность: {'достаточна' if P_rx_down_dBm >= rx_sensitivity_dBm else 'недостаточна'}"
    )
    print(
        f"SNR:\t{SNR_down_dB:.2f}\tдБ: {'достаточен для связи' if SNR_down_dB >= threshold_SINR_dB else 'недостаточен, связь невозможна'}"
    )
    print(
        f"SINR:\t{SINR_down_dB:.2f}\tдБ: {'достаточен для связи' if SINR_down_dB >= threshold_SINR_dB else 'недостаточен, связь невозможна'}"
    )
    if use_fspl:
        print(f"Эквивалентное расстояние: {d_km_down:.2f} км")

if display_uplink:
    print(f"\n=== Uplink ({f_up_MHz} МГц) ===")
    print(f"FSPL:\t{FSPL_up_dB:.2f}\tдБ")
    print(f"FSPL_self:\t{FSPL_self_up_dB:.2f}\tдБ")
    print(f"P_noise_out (усилитель):\t{P_noise_out_up_dBm:.2f}\tдБм")
    print(f"P_rx_filter:\t{P_rx_filter_up_dBm:.2f}\tдБм (мощность на входе фильтра)")
    print(f"P_rx (2130 МГц):\t{P_rx_up_dBm:.2f}\tдБм (полезный сигнал)")
    print(f"P_rx (880 МГц):\t{I_up_dBm:.2f}\tдБм (интерференция)")
    print(f"Разница мощностей:\t{P_rx_up_dBm - I_up_dBm:.2f}\tдБ")
    print(
        f"Чувствительность: {'достаточна' if P_rx_up_dBm >= rx_sensitivity_dBm else 'недостаточна'}"
    )
    print(
        f"SNR:\t{SNR_up_dB:.2f}\tдБ (без обратного канала): {'достаточен для связи' if SNR_up_dB >= threshold_SINR_dB else 'недостаточен, связь невозможна'}"
    )
    print(
        f"SINR:\t{SINR_up_dB:.2f}\tдБ: {'достаточен для связи' if SINR_up_dB >= threshold_SINR_dB else 'недостаточен, связь невозможна'}"
    )
    if use_fspl:
        print(f"Эквивалентное расстояние: {d_km_up:.2f} км")


# Схема расчёта SNR и SINR


def concat_multiline_strings(strings):
    lines = [s.splitlines() for s in strings]
    max_lines = max(len(line) for line in lines)
    return "\n".join(
        "".join(lines[j][i] if i < len(lines[j]) else "" for j in range(len(lines)))
        for i in range(max_lines)
    )


"""
Для ASCII-графики в таблицах и схемах используйте:
Рамки: ┌ ┐ └ ┘ ─ │ ┬ ┴ ├ ┤
Стрелки: → ← ↑ ↓ > < ^ v
Соединения: ┼ ═ ║
"""

# ASCII-схема
ASCII_HEADER = """
 <%s Downlink (%s) %s d = %s %s
 """ % (
    "─" * 53,
    f"{f_down_MHz:.1f} MHz".rjust(10),
    "─" * 5,
    f"{d_km:.1f} км".ljust(7),
    "─" * 54,
)

ASCII_FOOTER = """
 %s Uplink (%s) %s d = %s %s>

""" % (
    "─" * 55,
    f"{f_up_MHz:.1f} MHz".rjust(10),
    "─" * 5,
    f"{d_km:.1f} км".ljust(7),
    "─" * 54,
)

SDR_1_RX = """
┌────────────────┐
│    SDR 1 RX    │
│      P_in:     │
│  %s дБм   │
└────────────────┘
                  
""" % f"{P_rx_down_dBm:.2f}".rjust(
    7
)

SDR_1_TX = """
                  
┌────────────────┐
│    SDR 1 TX    │
│      P_out:    │
│  %s дБм   │
└────────────────┘
""" % f"{SDR_Pout_up_dBm:.2f}".rjust(
    7
)

SDR_1_RX_INPUT = """
   SNR         
   %s   
<──────────────
<──────────────
   %s  
   SINR        
""" % (
    f"{SNR_down_dB:.2f} дБ".ljust(9),
    f"{SINR_down_dB:.2f} дБ".ljust(10),
)

SDR_1_TX_OUTPUT = """
               
               
               
──────────────>
               
               
"""

SDR_1_RX_FILTER = """
┌───────────────────┐
│       FILTER      │
│ L_pass: %s │
│ L_stop: %s │
└───────────────────┘
                     
""" % (
    f"{L_pass_down_dB:.2f} дБ".rjust(9),
    f"{L_stop_down_dB:.2f} дБ".rjust(9),
)

SDR_1_TX_AMP = """
                     
┌───────────────────┐
│        AMP        │
│   Ku: %s   │
│                   │
└───────────────────┘
""" % f"{Ku_up_dB:.2f} дБ".rjust(
    9
)

SDR_1_RX_FILTER_INPUT = """
 P_filter_in 
 %s 
<────────────
<─────────┐  
     FSPL │  
 %s │  
""" % (
    f"{P_rx_filter_down_dBm:.2f} дБм".rjust(11),
    f"{FSPL_self_down_dB:.2f}".rjust(8),
)

SDR_1_TX_AMP_OUTPUT = """
       дБ │  
          │  
          │  
──────────┴─>
    P_out    
 %s 
""" % f"{P_tx_up_dBm:.2f} дБм".rjust(
    11
)

CHANNEL_UP_PART = """
┌───────────────┐
│   Downlink    │
│     FSPL      │
│  %s  │
│               │
│ ───────────── │
""" % f"{FSPL_down_dB:.2f} дБм".rjust(
    11
)

CHANNEL_DOWN_PART = """
│ ───────────── │
│               │
│    Uplink     │
│     FSPL      │
│  %s  │
└───────────────┘
""" % f"{FSPL_up_dB:.2f} дБм".rjust(
    11
)

SDR_2_TX_AMP_OUTPUT = """
    P_out    
 %s 
<──────┬─────
       │     
       │     
       │     
""" % f"{P_tx_down_dBm:.2f} дБм".rjust(
    11
)

SDR_2_RX_FILTER_INPUT = """
       │     
       │     
       └────>
────────────>
             
             
"""

SDR_2_TX_AMP = """
┌───────────────────┐
│        AMP        │
│   Ku: %s   │
│                   │
└───────────────────┘
                     
""" % f"{Ku_down_dB:.2f} дБ".rjust(
    9
)

SDR_2_RX_FILTER = """
                     
┌───────────────────┐
│       FILTER      │
│ L_pass: %s │
│ L_stop: %s │
└───────────────────┘
""" % (
    f"{L_pass_up_dB:.2f} дБ".rjust(9),
    f"{L_stop_up_dB:.2f} дБ".rjust(9),
)

SDR_2_TX_OUTPUT = """
               
               
<──────────────
               
               
               
"""

SDR_2_RX_INPUT = """
   SNR         
   %s   
──────────────>
──────────────>
   %s  
   SINR        
""" % (
    f"{SNR_up_dB:.2f} дБ".ljust(9),
    f"{SINR_up_dB:.2f} дБ".ljust(10),
)

SDR_2_TX = """
┌────────────────┐
│    SDR 2 TX    │
│      P_out:    │
│  %s дБм   │
└────────────────┘
                  
""" % f"{SDR_Pout_down_dBm:.2f}".rjust(
    7
)

SDR_2_RX = """
                  
┌────────────────┐
│    SDR 2 RX    │
│      P_in:     │
│  %s дБм   │
└────────────────┘
""" % f"{P_rx_up_dBm:.2f}".rjust(
    7
)


FIRST_ROW = concat_multiline_strings(
    [
        SDR_1_RX,
        SDR_1_RX_INPUT,
        SDR_1_RX_FILTER,
        SDR_1_RX_FILTER_INPUT,
        CHANNEL_UP_PART,
        SDR_2_TX_AMP_OUTPUT,
        SDR_2_TX_AMP,
        SDR_2_TX_OUTPUT,
        SDR_2_TX,
    ]
)
SECOND_ROW = concat_multiline_strings(
    [
        SDR_1_TX,
        SDR_1_TX_OUTPUT,
        SDR_1_TX_AMP,
        SDR_1_TX_AMP_OUTPUT,
        CHANNEL_DOWN_PART,
        SDR_2_RX_FILTER_INPUT,
        SDR_2_RX_FILTER,
        SDR_2_RX_INPUT,
        SDR_2_RX,
    ]
)

# Формулы для Downlink
if draw_formulas and display_downlink:
    print(f"\nDownlink ({f_down_MHz} МГц):")
    print(f"P_rx (880 МГц) = SDR_Pout + Ku - L_tx + G_t - FSPL + G_r - L_rx - L_pass")
    print(
        f"     = {SDR_Pout_down_dBm:.2f} + {Ku_down_dB:.2f} - {L_tx_dB:.2f} + {G_t_dBi:.2f} - {FSPL_down_dB:.2f} + {G_r_dBi:.2f} - {L_rx_dB:.2f} - {L_pass_down_dB:.2f} = {P_rx_down_dBm:.2f} дБм ({S_lin:.2e} мВт)"
    )
    print(
        f"P_rx (2130 МГц) = SDR_Pout_up + Ku_up - L_tx + G_t - FSPL_self + G_r - L_stop"
    )
    print(
        f"     = {SDR_Pout_up_dBm:.2f} + {Ku_up_dB:.2f} - {L_tx_dB:.2f} + {G_t_dBi:.2f} - {FSPL_self_down_dB:.2f} + {G_r_dBi:.2f} - {L_stop_down_dB:.2f} = {I_down_dBm:.2f} дБм ({I_lin:.2e} мВт)"
    )
    print(
        f"Разница мощностей = P_rx (880 МГц) - P_rx (2130 МГц) = {P_rx_down_dBm:.2f} - {I_down_dBm:.2f} = {P_rx_down_dBm - I_down_dBm:.2f} дБ"
    )
    print(
        f"SNR  = P_rx (880 МГц) - N = {P_rx_down_dBm:.2f} - {N_dBm:.2f} = {SNR_down_dB:.2f} дБ"
    )
    print(
        f"SINR = 10 * log10(S / (N + I)), где S = {S_lin:.2e} мВт, N = {N_lin:.2e} мВт, I = {I_lin:.2e} мВт = {SINR_down_dB:.2f} дБ"
    )

if draw_scheme:
    print("\n=== Схема расчёта SNR и SINR ===")
    print(ASCII_HEADER, end="")
    print(FIRST_ROW, end="")
    print(SECOND_ROW)
    print(ASCII_FOOTER)

# Формулы для Uplink
if draw_formulas and display_uplink:
    print(f"\nUplink ({f_up_MHz} МГц):")
    print(f"P_rx (2130 МГц) = SDR_Pout + Ku - L_tx + G_t - FSPL + G_r - L_rx - L_pass")
    print(
        f"     = {SDR_Pout_up_dBm:.2f} + {Ku_up_dB:.2f} - {L_tx_dB:.2f} + {G_t_dBi:.2f} - {FSPL_up_dB:.2f} + {G_r_dBi:.2f} - {L_rx_dB:.2f} - {L_pass_up_dB:.2f} = {P_rx_up_dBm:.2f} дБм ({S_lin_up:.2e} мВт)"
    )
    print(
        f"P_rx (880 МГц) = SDR_Pout_down + Ku_down - L_tx + G_t - FSPL_self + G_r - L_stop"
    )
    print(
        f"     = {SDR_Pout_down_dBm:.2f} + {Ku_down_dB:.2f} - {L_tx_dB:.2f} + {G_t_dBi:.2f} - {FSPL_self_up_dB:.2f} + {G_r_dBi:.2f} - {L_stop_up_dB:.2f} = {I_up_dBm:.2f} дБм ({I_lin_up:.2e} мВт)"
    )
    print(
        f"Разница мощностей = P_rx (2130 МГц) - P_rx (880 МГц) = {P_rx_up_dBm:.2f} - {I_up_dBm:.2f} = {P_rx_up_dBm - I_up_dBm:.2f} дБ"
    )
    print(
        f"SNR  = P_rx (2130 МГц) - N = {P_rx_up_dBm:.2f} - {N_dBm:.2f} = {SNR_up_dB:.2f} дБ"
    )
    print(
        f"SINR = 10 * log10(S / (N + I)), где S = {S_lin_up:.2e} мВт, N = {N_lin:.2e} мВт, I = {I_lin_up:.2e} мВт = {SINR_up_dB:.2f} дБ"
    )
