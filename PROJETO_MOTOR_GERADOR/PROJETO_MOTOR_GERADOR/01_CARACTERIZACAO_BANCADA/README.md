# 01 · Caracterização da bancada

## Componentes
Motor DC acionador; motor DC como gerador; acoplamento mecânico; driver L298N; fonte DC;
filtro RC; Arduino Mega 2560; computador com Python (aquisição e armazenamento).

## Pinos do Arduino (conforme o firmware)
| Função | Pino |
|---|---|
| Leitura analógica da tensão do gerador (após filtro RC) | A5 |
| PWM para o L298N | 7 |
| Sentido (IN1 / IN2) | 8 / 9 (fixos: LOW / HIGH, um só sentido) |

ADC de 10 bits, referência 5 V: `tensao = ADC * 5.0 / 1023`.

## Protocolo serial (38400 baud, linhas terminadas em `\n`)
| Sentido | Mensagem |
|---|---|
| PC → Arduino | `U,<pwm>` com pwm limitado a 0–255; `STOP` desliga o motor |
| Arduino → PC | `D,<amostra>,<pwm>,<tensao>` (uma resposta por comando `U`) |

O comando equivalente em volts é `pwm * V_SUPPLY / 255`. O firmware não tem temporização
própria: o período de amostragem é ditado pelo script Python.

## Onde colocar os arquivos
- Firmware: `firmware_arduino/bancada_motor_gerador/bancada_motor_gerador.ino`
  (o `.ino` precisa ter o mesmo nome da pasta para abrir na Arduino IDE).
- Fotos e diagrama de ligação: nesta pasta (`fotos/`, `esquema/`).
