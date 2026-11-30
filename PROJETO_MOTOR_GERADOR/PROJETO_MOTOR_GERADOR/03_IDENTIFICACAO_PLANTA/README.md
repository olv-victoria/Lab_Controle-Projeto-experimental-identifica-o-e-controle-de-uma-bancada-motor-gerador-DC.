# 03 · Identificação da planta

Notebook: `identificacao_resposta_degrau.ipynb` (K = Δy/Δu e τ = tempo para 63,2 % da variação).
O notebook lê o CSV de um caminho do Google Drive; ajuste para
`../02_ENSAIOS_MALHA_ABERTA/dados/<arquivo>.csv`.

O ganho e a constante de tempo representam o conjunto acionamento + motores + acoplamento +
filtro RC + medição, em torno do ponto de operação, e não só os motores.
Valores adotados: ver `docs/PENDENCIAS_E_INCONSISTENCIAS.md` (item 1) antes de citar K e τ.
