"""
Пример работы с ЦАП E-502
"""
#!/usr/bin/python3-32
# -*- coding: utf-8 -*-
import math
import array
import ctypes
from ctypes import cdll, Structure

# ------------------------------ Structure e502 -------------------------------------
class Read_x502(Structure):
    """структура чтения платы"""
    _pack_ = 1
    _fields_ = [('arr', ctypes.c_uint32 * 1),   # 1 список, т.к. одна плата
                ('devs', ctypes.c_uint32)]

class t_x502_cbr_coef(Structure):
    """структура калибровочных коэффициентов"""
    _pack_ = 1
    _fields_ = [('offs', ctypes.c_double),
                ('k', ctypes.c_double)]

class t_x502_cbr(Structure):
    """структура калибровочных коэффициентов"""
    _pack_ = 1
    _fields_ = [('adc', t_x502_cbr_coef*6),
                ('rez1', ctypes.c_uint32*64),
                ('dac', t_x502_cbr_coef*2),
                ('rez2', ctypes.c_uint32*20)]

class t_x502_info(Structure):
    """структура информации о плате"""
    _pack_ = 1
    _fields_ = [('BrdName', ctypes.c_char*32),
                ('SerNum', ctypes.c_char*32),
                ('devflags', ctypes.c_uint32),
                ('fpga_ver', ctypes.c_uint16),
                ('plda_ver', ctypes.c_uint8),
                ('board_rev', ctypes.c_uint8),
                ('mcu_firmware_ver', ctypes.c_uint32),
                ('factory_mac', ctypes.c_uint8*6),
                ('rezerv', ctypes.c_uint8*110),
                ('cbr', t_x502_cbr)]
# --------------------------------------------------------------------------------
pp = ctypes.pointer(Read_x502())
pp2 = ctypes.pointer(t_x502_info())

lib = cdll.LoadLibrary('lib\\e502api.dll')
lib2 = cdll.LoadLibrary('lib\\x502api.dll')

Create = lib2.X502_Create()
Open = lib.E502_OpenUsb(Create, 0)  # 0 - конект к первой подключенной плате
Info = lib2.X502_GetDevInfo(Create, pp2)
print (f'Create: {Create}')
print (f'Open: {Open}')
print (f'Info: {Info}')
print (f'BrdName: {pp2.contents.BrdName}')
print (f'SerNum: {pp2.contents.SerNum}')
print (f'devflags: {pp2.contents.devflags}')
print (f'fpga_ver: {pp2.contents.fpga_ver}')
print (f'plda_ver: {pp2.contents.plda_ver}')
print (f'board_rev: {pp2.contents.board_rev}')
print (f'mcu_firmware_ver: {pp2.contents.mcu_firmware_ver}')

for i in range(6):
    print (f'-->ADC cbr_offs {i}: {pp2.contents.cbr.adc[i].offs}')
    print (f'-->ADC cbr_koef {i}: {pp2.contents.cbr.adc[i].k}')

for i in range(2):
    print (f'-->DAC cbr_offs {i}: {pp2.contents.cbr.dac[i].offs}')
    print (f'-->DAC cbr_koef {i}: {pp2.contents.cbr.dac[i].k}')

lib2.X502_SetSyncMode (Create, 0)
lib2.X502_SetRefFreq(Create, 2000000)

def dac_synchr(rez):
    """работа с модулем при синхронном потоковом выводе на ЦАП"""
    # ========================= параметры ==========================================
    volt_dac_dc = [3000]                # DC mV
    volt_dac_ac = array.array('f', ())  # AC
    Um = 2000                           # rms AC mV
    f = 10000                           # Hz AC
    size = 1000000
    dac_numb = 0x10                     # 0x10-ЦАП1; 0x20-ЦАП2
    for x in range(size):
        y_sin_analog = (Um * (math.sin(x * 2 * math.pi * f / size))) * math.sqrt(2) * (30000 / 5000)
        volt_dac_ac.append(y_sin_analog)
    # ========================================================================
    if rez == 'DC':
        pyarr = (ctypes.c_double * len(volt_dac_dc))(*volt_dac_dc) # начальный массив с некалиброванными значениями
        volt_dac_ok = (ctypes.c_double * len(volt_dac_dc))()       # возвращаемый массив с калиброванными значениями

    elif rez == 'AC':
        pyarr = (ctypes.c_double * len(volt_dac_ac))(*volt_dac_ac)
        volt_dac_ok = (ctypes.c_double * len(volt_dac_ac))()

    #lib2.X502_AsyncOutDac(Create, 1, int(volt_dac[0]), 0x0002)
    lib2.X502_SetOutFreq(Create, ctypes.pointer(ctypes.c_double(size)))
    lib2.X502_StreamsEnable(Create, dac_numb)
    lib2.X502_PreloadStart(Create)

    for _ in range(500):
        lib2.X502_PrepareData(Create, pyarr, pyarr, 'NULL', size, 0x0002, volt_dac_ok)
        lib2.X502_Send(Create, volt_dac_ok, size, 10)
        lib2.X502_Configure(Create, 0)
        lib2.X502_StreamsStart(Create)

def close():
    """закрыть соединение"""
    lib2.X502_StreamsStop(Create)
    lib2.X502_Close(Create)
    lib2.X502_Free(Create)

if __name__ == '__main__':
    dac_synchr('DC') # set DC or AC
    close()
