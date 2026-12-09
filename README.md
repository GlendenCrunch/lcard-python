### L-CARD E14 & E-502 + python 👋
+ pip install: libusb1, matplotlib, numpy
+ Протестировано на платах: E14-440, E14-440D, L780, E-502
+ Python 3.11.9 32 bit 🐍:
  + lcio3_adc.py: пример работы АЦП E14, L780 используя функцию IoAsync для 4-х усилений (10, 2.5, 0.625, 0.1562);
  + lcio3_dac.py: пример работы ЦАП E14 используя функцию IoAsync;
  + lct3_e14_adc.py: пример работы АЦП E14 используя функции RequestBufferStream, FillDAQparameters и SetParametersStream для усиления 10, с опросом 16 каналов с частотой АЦП 400 кГц;
  + lct3_e502.py: пример работы ЦАП E-502
  + e502_libusb1.py: пример работы АЦП E-502 используя низкоуровневое описание
