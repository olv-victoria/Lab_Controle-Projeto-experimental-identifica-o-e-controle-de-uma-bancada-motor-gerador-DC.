# Pendências e inconsistências a resolver antes de fechar o relatório

Levantadas ao comparar o PDF de orientação, o firmware, os scripts Python e os dois notebooks.
Cada item indica o que decidir. Nada abaixo foi "corrigido" nos arquivos originais.

## 1. Dois modelos identificados diferentes (K e τ)

| Fonte | K [V/V] | τ [s] |
|---|---|---|
| PDF de orientação | 0,78 | 0,17 |
| Notebook de identificação (média de 4 trechos) | 0,692125 | 0,17625 |

Trechos do notebook: subidas k = 0,675 e 0,681 (τ = 0,145 e 0,145); descidas k = 0,725 e 0,6875
(τ = 0,215 e 0,200). Subida e descida diferem (≈ 0,68 / 0,145 s contra ≈ 0,71 / 0,21 s):
é uma assimetria real e deve ser discutida no relatório (zona morta, não linearidade).
**Decidir qual modelo é o oficial** e usá-lo em todo o texto. Os ganhos do PDF
(Kp = 5,256410; Ki = 49,038462) fecham com K = 0,78 e τ = 0,17 (ζ = 1, ωn = 15 rad/s).
Com K = 0,692125 e τ = 0,17625 os mesmos requisitos dariam outros ganhos (≈ 6,19 e ≈ 57,3).

## 2. Três conjuntos de ganhos em arquivos diferentes

| Onde | Kp | Ki |
|---|---|---|
| PDF (projeto) | P: 5 · PI: 5,256410 | PI: 49,038462 |
| Notebook P/PI, célula do PI (`ct.tf([4.9, 1.0],[1,0])`) | 4,9 | 1,0 |
| Script de malha fechada (comentário: "valores iniciais do código original") | 0,62 | 3,44 |

**O relatório deve citar os ganhos realmente usados em cada ensaio.** Registrar Kp, Ki, Ts, U0, Y0
em `parametros.txt` de cada pasta de ensaio. Se os ensaios foram feitos com os ganhos do
script (0,62 / 3,44), o PDF e a seção de projeto precisam dizer isso, ou os ensaios serem refeitos
com os ganhos projetados.

## 3. Escopo P e PI (sem PID)

O script de malha fechada ainda tem `Kd = 0.0` e o termo derivativo. Recomenda-se removê-los
(variáveis `Kd`, `derivada_saida`, `saida_anterior`) e trocar o título do gráfico
("Controle P em Malha Fechada" → "Controle PI em Malha Fechada" ou parametrizar por Ki).
Com `Ki = 0` o mesmo script implementa o P.

## 4. Amplitude da referência × erro previsto do P

O erro estacionário do P é `e_ss = ΔR / (1 + K·Kp)`, em que ΔR é o desvio da referência em
relação ao ponto de operação. O 0,102 V do PDF corresponde a ΔR = 0,5 V
(0,5 / 4,9). O script usa onda quadrada de amplitude 1 V (±1 V em torno de Y0, degraus de 2 V),
o que prevê 1 / 4,9 ≈ 0,204 V para K = 0,78. Alinhar o ensaio ao texto ou o texto ao ensaio.

Também: `Y0 = 2.5` é marcado no código como valor "ilustrativo, a substituir pelo medido", e o
gráfico tem `yticks` fixos (1.5, 2.2, 2.8, 3.5, 3.745). Registrar o Y0 realmente medido.

## 5. Onde o controlador roda e qual o período real

- O PDF diz que os controladores foram implementados no Arduino Mega 2560. Nos códigos
  enviados, o controle (PI/anti-windup) roda **em Python no computador**; o Arduino só aplica o PWM
  e devolve a leitura do ADC pela serial. O relatório deve descrever isso (ou apontar o
  código de controle embarcado, se existir).
- Ts nominal = 100 ms, imposto por `time.sleep`; o tempo nos CSVs é `n·Ts`, não o medido.
  Registrar o período real (`Tempo_real_s`, ver `PATCH_controle_malha_fechada.md`).
- Com τ ≈ 0,17 s, são ≈ 1,7 amostras por constante de tempo. Os tempos de subida e acomodação
  previstos em malha fechada (ver item 7) são da ordem de 0,07 a 0,3 s, ou seja, de 1 a 3
  períodos. **Os tempos medidos terão resolução de 0,1 s** e o relatório deve dizer isso.
  Se possível, repetir os ensaios com Ts menor (o notebook discretiza com Ts = 0,01 s).
- Discretização: o notebook usa Tustin (`c2d`, Ts = 0,01 s); o script integra por Euler
  (`integral += erro·Ts`, Ts = 0,1 s). Documentar a diferença.

## 6. O que os CSVs realmente contêm

- Malha aberta: `Tempo_s, Referencia_V, Saida_V`. O PDF lista também PWM, ponto de operação e
  tensão de alimentação; **não são gravados**. Registrar esses parâmetros no README da pasta
  ou incluí-los no script.
- Malha fechada: o script enviado **não grava CSV** (só gráficos). Sem CSV não há como calcular
  as métricas da seção 10. Aplicar `PATCH_controle_malha_fechada.md` e refazer/salvar os ensaios.

## 7. Simulações do PDF que não aparecem nos notebooks

Presentes: resposta ao degrau em malha aberta, malha fechada com P e PI, sinal de controle
(`feedback(Gc, G)`), LGR, discretização (Tustin). **Não encontrados**: diagramas de Bode e
margens de estabilidade, efeito da saturação do atuador, efeito do anti-windup (o anti-windup
só existe no script de malha fechada, não foi simulado). Ou se fazem essas simulações, ou o
relatório não deve afirmá-las.

Previsões do modelo do PDF (K = 0,78; τ = 0,17; ganhos do PDF), calculadas por simulação linear:
- P (Kp = 5): subida 10–90 % ≈ 0,076 s; acomodação 2 % ≈ 0,14 s; sobressinal 0 %; e_ss = 0,102 V para ΔR = 0,5 V.
- PI (5,2564 / 49,0385): subida ≈ 0,071 s; acomodação 2 % ≈ 0,30 s; **sobressinal ≈ 4,3 %**
  (apesar de ζ = 1, o zero do PI introduz sobressinal); e_ss = 0.
  Isso é previsão de modelo, não resultado experimental.

## 8. Higiene do repositório

- Notebooks leem do Google Drive (`drive.mount`, caminho absoluto). Trocar por caminho relativo.
- `PORTA = 'COM10'` fixa nos scripts; deixar configurável.
- Nome do CSV de malha aberta: o notebook comenta dúvida sobre "set_ point" com espaço. Padronizar.
