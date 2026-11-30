# Alterações mínimas em `controle_malha_fechada.py`

Objetivo: gravar o CSV do ensaio e o período real de amostragem, e deixar o escopo em P/PI.

**1. Antes do laço `for n in range(numAmostras)`** (junto aos outros vetores):

```python
t_real = np.zeros(numAmostras)
t_ini = time.monotonic()
```

**2. Dentro do laço, logo após registrar `y[n]`** (seção 11.7):

```python
t_real[n] = time.monotonic() - t_ini
```

**3. No bloco `finally`, antes de `conexao.close()`** (assim o CSV é salvo mesmo se o ensaio abortar):

```python
import pandas as pd
rotulo = "P" if Ki == 0 else "PI"
nome_csv = f"ensaio_{rotulo}_Kp{Kp}_Ki{Ki}_Ts{Ts}.csv"
pd.DataFrame({
    "Tempo_s": tempo,
    "Referencia_V": r,
    "Saida_V": y,
    "Comando_V": u_control,
    "Comando_Arduino_V": u,
    "Tempo_real_s": t_real,
}).to_csv(nome_csv, index=False, sep=";", decimal=",")
print("CSV salvo:", nome_csv)
```

**4. Escopo P/PI:** remover `Kd`, `derivada_saida`, `saida_anterior` e o termo `- Kd * derivada_saida`;
trocar o título do gráfico para refletir P ou PI.

**5. Parâmetros:** definir `Kp`/`Ki` com os valores do projeto escolhido (item 2 de
`PENDENCIAS_E_INCONSISTENCIAS.md`) e `Y0` com o valor **medido** em regime no comando `U0`.
