# Identificação e controle de uma bancada motor-gerador DC

Projeto da disciplina de Laboratório de Sistemas de Controle: identificação de um
modelo de primeira ordem e projeto, simulação e implementação de controladores
**P** e **PI** (não há PID neste trabalho) em uma bancada motor-gerador DC.

## Equipe

| Integrante | Responsabilidade principal |
|---|---|
| [Nome do Aluno 1] | Ensaios de malha aberta, aquisição e organização dos dados |
| [Nome do Aluno 2] | Identificação da planta (K, τ) e simulações |
| [Nome do Aluno 3] | Controladores P e PI, ensaios em malha fechada e análise |

## Bancada

Motor DC acionador → acoplamento mecânico → motor DC operando como gerador → filtro RC →
entrada analógica A5 do Arduino Mega 2560. Acionamento por driver L298N com fonte DC
(tensão de alimentação configurável nos scripts). Comunicação serial a 38400 baud com um
programa Python no computador. Detalhes em `01_CARACTERIZACAO_BANCADA/`.

## Estrutura

| Pasta | Conteúdo |
|---|---|
| `01_CARACTERIZACAO_BANCADA/` | Firmware do Arduino, descrição da montagem, fotos/esquema |
| `02_ENSAIOS_MALHA_ABERTA/` | Script de ensaio em malha aberta e CSVs gerados |
| `03_IDENTIFICACAO_PLANTA/` | Notebook de identificação (ganho K e constante de tempo τ) |
| `04_SIMULACOES_P_PI/` | Notebook de projeto e simulação dos controladores |
| `05_IMPLEMENTACAO_MALHA_FECHADA/` | Script de malha fechada e CSVs dos ensaios (P e PI) |
| `06_RELATORIO_FINAL/` | Relatório e figuras |
| `tools/` | `analise_malha_fechada.py`: métricas calculadas a partir dos CSVs |
| `docs/` | Pendências e inconsistências a resolver antes de fechar o relatório |

## Como reproduzir

```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

1. Gravar o firmware de `01_CARACTERIZACAO_BANCADA/firmware_arduino/` no Arduino Mega 2560.
2. Ajustar `PORTA` (ex.: `COM10`) e `V_SUPPLY` nos scripts Python.
3. Malha aberta → CSV em `02_ENSAIOS_MALHA_ABERTA/dados/`; identificar K e τ no notebook de `03_`.
4. Malha fechada (P e PI) → CSVs em `05_.../CONTROLADOR_P/` e `.../CONTROLADOR_PI/`.
5. Métricas:

```bash
python tools/analise_malha_fechada.py 05_IMPLEMENTACAO_MALHA_FECHADA/CONTROLADOR_PI/ensaio_01.csv --nome PI --umax 15
```

## Sobre os resultados

Todos os valores experimentais do relatório (tempo de subida, acomodação, erro estacionário,
sobressinal, esforço de controle, saturação) são **calculados dos CSVs** por
`tools/analise_malha_fechada.py`. Nenhum valor é preenchido manualmente.

## Créditos

Os notebooks de `03_` e `04_` partem do material da Monitoria em Sistemas de Controle para
Engenharia (coord. Cleison Silva; monitor Felipe Piano) e foram adaptados pela equipe.
Confirme com o professor se o repositório pode ser público.
