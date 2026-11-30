#!/usr/bin/env python3
"""
Métricas de malha fechada a partir do CSV de um ensaio (P ou PI).

Não gera nem assume dados: tudo é calculado do arquivo informado.

CSV esperado (sep=';', decimal=','):
    Tempo_s ; Referencia_V ; Saida_V ; Comando_V     (obrigatórias)
    Comando_Arduino_V ; Tempo_real_s                 (opcionais)

Cada mudança de patamar da referência define um degrau. Para cada degrau:
  y0 = valor médio da saída antes do degrau (últimos 20 % do patamar anterior;
       no primeiro degrau, a primeira amostra)
  yf = valor médio da saída nos últimos 20 % do patamar
  A  = yf - y0
  tempo de subida      : 10 % -> 90 % de A (interpolação linear)
  tempo de acomodação  : último instante fora da faixa de ±tol·|A| em torno de yf
  sobressinal [%]      : max((y - yf)·sinal(A)) / |A| · 100, mínimo 0
  erro estacionário    : referência do patamar - yf
  esforço de controle  : máx., mín., desvio-padrão e variação total Σ|Δu| de Comando_V
  saturação            : fração de amostras do patamar com Comando_V em umin/umax
Resolução temporal: os tempos têm resolução de 1 período de amostragem (Ts).
"""
import argparse
import os
import sys

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def carregar(caminho):
    df = pd.read_csv(caminho, sep=";", decimal=",")
    obrig = ["Tempo_s", "Referencia_V", "Saida_V", "Comando_V"]
    faltam = [c for c in obrig if c not in df.columns]
    if faltam:
        sys.exit(f"Colunas ausentes em {caminho}: {faltam}")
    return df


def cruza(t, y, nivel, subindo):
    """Primeiro instante em que y cruza 'nivel' (interpolação linear)."""
    for i in range(1, len(y)):
        a, b = y[i - 1], y[i]
        if (subindo and a < nivel <= b) or (not subindo and a > nivel >= b):
            return t[i - 1] + (nivel - a) * (t[i] - t[i - 1]) / (b - a)
    return np.nan


def metricas_degrau(t, r, y, u, y0, umin, umax, tol, t_ext, y_ext):
    n = len(t)
    cauda = slice(int(n * 0.8), n)
    yf = float(np.mean(y[cauda]))
    A = yf - y0
    sinal = np.sign(A) if A != 0 else 1.0
    out = dict(amplitude_degrau_V=float(r[-1] - y0), y0_V=y0, yf_V=yf)
    if abs(A) < 1e-9:
        out.update(t_subida_s=np.nan, t_acomod_s=np.nan, sobressinal_pct=np.nan)
    else:
        sobe = A > 0
        # janela estendida (inclui a amostra anterior ao degrau) para não perder o cruzamento
        t10 = cruza(t_ext, y_ext, y0 + 0.1 * A, sobe)
        t90 = cruza(t_ext, y_ext, y0 + 0.9 * A, sobe)
        fora = np.where(np.abs(y - yf) > tol * abs(A))[0]
        if len(fora) == 0:
            t_acom = 0.0
        elif fora[-1] >= n - 1:
            t_acom = np.nan  # não acomodou dentro do patamar
        else:
            t_acom = t[fora[-1] + 1] - t[0]
        ov = max(0.0, float(np.max((y - yf) * sinal)) / abs(A) * 100)
        out.update(t_subida_s=(t90 - t10) if not np.isnan(t10 + t90) else np.nan,
                   t_acomod_s=t_acom, sobressinal_pct=ov)
    out.update(
        erro_estacionario_V=float(r[-1] - yf),
        u_max_V=float(np.max(u)), u_min_V=float(np.min(u)),
        u_std_V=float(np.std(u)), u_variacao_total_V=float(np.sum(np.abs(np.diff(u)))),
        saturacao_pct=float(np.mean((u >= umax - 1e-6) | (u <= umin + 1e-6)) * 100),
    )
    return out


def analisar(df, umin, umax, tol):
    t = df["Tempo_s"].to_numpy(float)
    r = df["Referencia_V"].to_numpy(float)
    y = df["Saida_V"].to_numpy(float)
    u = df["Comando_V"].to_numpy(float)
    cortes = np.r_[0, np.where(np.abs(np.diff(r)) > 1e-6)[0] + 1, len(r)]
    linhas = []
    for k in range(len(cortes) - 1):
        a, b = cortes[k], cortes[k + 1]
        if b - a < 5:
            continue
        if k == 0:
            y0 = float(y[0])
        else:
            ant0 = cortes[k - 1]
            y0 = float(np.mean(y[ant0 + int((a - ant0) * 0.8):a]))
        e0 = max(a - 1, 0)
        m = metricas_degrau(t[a:b], r[a:b], y[a:b], u[a:b], y0, umin, umax, tol, t[e0:b], y[e0:b])
        m.update(degrau=k + 1, t_inicio_s=float(t[a]), referencia_V=float(r[a]),
                 sentido="subida" if m["yf_V"] > y0 else "descida",
                 erro_estacionario_abs_V=abs(m["erro_estacionario_V"]))
        linhas.append(m)
    return pd.DataFrame(linhas), (t, r, y, u)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    p.add_argument("csv")
    p.add_argument("--nome", default="ensaio", help="rótulo (ex.: P, PI)")
    p.add_argument("--umax", type=float, default=15.0, help="limite superior do comando [V]")
    p.add_argument("--umin", type=float, default=0.0, help="limite inferior do comando [V]")
    p.add_argument("--tol", type=float, default=0.02, help="faixa de acomodação (0.02 = 2 %%)")
    p.add_argument("--saida", default=None, help="pasta de saída (padrão: <pasta do csv>/resultados)")
    a = p.parse_args()

    df = carregar(a.csv)
    res, (t, r, y, u) = analisar(df, a.umin, a.umax, a.tol)
    pasta = a.saida or os.path.join(os.path.dirname(os.path.abspath(a.csv)), "resultados")
    os.makedirs(pasta, exist_ok=True)
    base = os.path.splitext(os.path.basename(a.csv))[0]

    ts = float(np.mean(np.diff(t)))
    print(f"\n== {a.nome} | {a.csv} | Ts nominal ≈ {ts:.4f} s | {len(res)} degraus ==")
    if "Tempo_real_s" in df.columns:
        dt = np.diff(df["Tempo_real_s"].to_numpy(float))
        print(f"Período real: média {dt.mean():.4f} s, máx {dt.max():.4f} s, desvio {dt.std():.4f} s")
    pd.set_option("display.width", 200)
    print(res.round(4).to_string(index=False))
    cols = ["t_subida_s", "t_acomod_s", "sobressinal_pct", "erro_estacionario_abs_V",
            "u_max_V", "u_variacao_total_V", "saturacao_pct"]
    print("\nMédia por sentido (subida e descida separados; a planta é assimétrica):")
    print(res.groupby("sentido")[cols].agg(["mean", "std", "count"]).round(4).T.to_string())
    print("\nMédia geral:\n", res[cols].mean().round(4).to_string())
    res.to_csv(os.path.join(pasta, f"metricas_{base}.csv"), sep=";", decimal=",", index=False)

    fig, ax = plt.subplots(2, 1, figsize=(10, 6), sharex=True)
    ax[0].plot(t, r, "b-", label="Referência")
    ax[0].plot(t, y, "r-", label="Saída medida")
    ax[0].set_ylabel("Tensão [V]"); ax[0].legend(); ax[0].grid(True)
    ax[0].set_title(f"{a.nome} — {base}")
    ax[1].plot(t, u, "k-", label="Comando")
    ax[1].axhline(a.umax, color="gray", ls=":"); ax[1].axhline(a.umin, color="gray", ls=":")
    ax[1].set_ylabel("Comando [V]"); ax[1].set_xlabel("Tempo [s]"); ax[1].grid(True)
    fig.tight_layout()
    fig.savefig(os.path.join(pasta, f"{base}.png"), dpi=150)
    print(f"\nSalvo em: {pasta}")


if __name__ == "__main__":
    main()
