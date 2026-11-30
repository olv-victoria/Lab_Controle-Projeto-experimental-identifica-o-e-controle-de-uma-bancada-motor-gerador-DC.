# 05 · Implementação em malha fechada

- Script: `controle_malha_fechada.py` (controlador executado no **computador**; o Arduino faz
  a interface de PWM e leitura do ADC pela serial).
- Um CSV por ensaio, em `CONTROLADOR_P/` ou `CONTROLADOR_PI/`, nas mesmas condições
  (mesmo U0, Y0, amplitude, frequência, Ts).
- Colunas esperadas por `tools/analise_malha_fechada.py` (separador `;`, decimal `,`):
  `Tempo_s; Referencia_V; Saida_V; Comando_V` (opcionais: `Comando_Arduino_V`, `Tempo_real_s`).
- Registre em cada pasta um `parametros.txt` com Kp, Ki, Ts, U0, Y0, V_SUPPLY e data.
