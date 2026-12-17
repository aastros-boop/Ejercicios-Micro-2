# Taller L · Parte B (Punto 10c): subasta de segundo precio con reserva
# Usa la función `subasta()` ORIGINAL de semana14_mecanismos/01_subastas.py, extraída con `ast`
# (no se ejecuta el resto del archivo, que guarda figuras en el repositorio).
from __future__ import annotations

import ast
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

AQUI = Path(__file__).resolve().parent
ORIGINAL = AQUI.parents[1] / "semana14_mecanismos" / "01_subastas.py"
arbol = ast.parse(ORIGINAL.read_text(encoding="utf-8"))
fun = next(n for n in arbol.body if isinstance(n, ast.FunctionDef) and n.name == "subasta")
ns = {"np": np}
exec(compile(ast.Module(body=[fun], type_ignores=[]), str(ORIGINAL), "exec"), ns)
subasta = ns["subasta"]

VMAX = 100.0
N_POSTORES = 2
SIMULACIONES = 200_000
SEMILLA = 20261210                      # la misma semilla del archivo original
rng = np.random.default_rng(SEMILLA)
vals = rng.uniform(0, VMAX, size=(SIMULACIONES, N_POSTORES))   # mismos valores para todas las reservas


def teoria(r: float, vmax: float = VMAX) -> float:
    """Recaudo esperado, 2 postores U[0, vmax], segundo precio con reserva r: vmax (1/3 + x² - 4x³/3), x = r/vmax."""
    x = r / vmax
    return vmax * (1 / 3 + x ** 2 - 4 * x ** 3 / 3)


def correr(r: float) -> dict:
    rec, vendio, _ = subasta(vals, "segundo", reserva=r)
    ee = rec.std(ddof=1) / np.sqrt(len(rec))
    t = teoria(r)
    return {"reserva": r, "recaudo promedio": rec.mean(), "error estándar": ee, "teoría": t,
            "diferencia (sim - teoría)": rec.mean() - t,
            "z = dif / EE": (rec.mean() - t) / ee if ee > 0 else np.nan,   # r = 100: nunca se vende, EE = 0
            "% sin vender": 100 * (1 - vendio.mean()),
            "% vende a la reserva": 100 * np.mean(vendio & (np.sort(vals, axis=1)[:, -2] < r)),
            "desv. est. del recaudo": rec.std(ddof=1)}


# %% B1-B2
b1 = pd.DataFrame([correr(0.0), correr(50.0)])
print(f"B1-B2. n = {N_POSTORES}, {SIMULACIONES:,} simulaciones, semilla {SEMILLA}")
print(b1.round(4).to_string(index=False))
b1.to_csv(AQUI / "B1_B2_reserva_0_vs_50.csv", index=False, encoding="utf-8-sig")

# Diferencia pareada (mismos valores en ambos casos) y su EE
r0, _, _ = subasta(vals, "segundo", reserva=0.0)
r50, _, _ = subasta(vals, "segundo", reserva=50.0)
d = r50 - r0
print(f"Ganancia por la reserva: {d.mean():.4f} (EE pareado {d.std(ddof=1) / np.sqrt(len(d)):.4f}); teoría {125/3 - 100/3:.4f}")

# Descomposición del caso reserva = 50 (para comparar con la cuenta del enunciado)
altos = (vals >= 50).sum(axis=1)
desc = pd.DataFrame({
    "caso": ["ninguno ≥ 50", "solo uno ≥ 50", "ambos ≥ 50"],
    "prob. simulada": [np.mean(altos == 0), np.mean(altos == 1), np.mean(altos == 2)],
    "prob. teórica": [0.25, 0.5, 0.25],
    "recaudo promedio en el caso": [r50[altos == 0].mean(), r50[altos == 1].mean(), r50[altos == 2].mean()],
    "recaudo teórico en el caso": [0.0, 50.0, 50 + 50 / 3],
})
print(desc.round(4).to_string(index=False))
desc.to_csv(AQUI / "B2_descomposicion_reserva50.csv", index=False, encoding="utf-8-sig")

# %% B3. Barrido de la reserva
b3 = pd.DataFrame([correr(float(r)) for r in range(0, 101, 5)])
print("\nB3. Barrido de la reserva")
print(b3[["reserva", "recaudo promedio", "error estándar", "teoría", "z = dif / EE", "% sin vender"]].round(3).to_string(index=False))
b3.to_csv(AQUI / "B3_barrido_reserva.csv", index=False, encoding="utf-8-sig")
imax = b3["recaudo promedio"].idxmax()
print(f"Máximo simulado: reserva {b3.loc[imax, 'reserva']:.0f}, recaudo {b3.loc[imax, 'recaudo promedio']:.3f}")
for r in (45, 50, 55):
    fila = b3[b3.reserva == r].iloc[0]
    print(f"  r={r}: {fila['recaudo promedio']:.3f} ± {fila['error estándar']:.3f}")

AZUL, NARANJA, TINTA, TINTA2, GRILLA = "#257de0", "#f47230", "#191919", "#666666", "#e5e5e5"
fig, ax = plt.subplots(figsize=(7, 4), dpi=200)
rr = np.linspace(0, 100, 401)
ax.plot(rr, [teoria(r) for r in rr], color=NARANJA, lw=2, label="Teoría: 100·(1/3 + x² − 4x³/3), x = r/100")
ax.plot(b3["reserva"], b3["recaudo promedio"], "o", color=AZUL, ms=6, mec="white", mew=1.5,
        label=f"Simulación ({SIMULACIONES:,} subastas por punto)".replace(",", "."))
ax.plot(b3.loc[imax, "reserva"], b3.loc[imax, "recaudo promedio"], "o", ms=12, mfc="none", mec=TINTA, mew=1.5)
ax.annotate(f"Máximo simulado: r = {b3.loc[imax, 'reserva']:.0f}\nrecaudo = {b3.loc[imax, 'recaudo promedio']:.2f}",
            xy=(b3.loc[imax, "reserva"], b3.loc[imax, "recaudo promedio"]), xytext=(62, 43),
            fontsize=8, color=TINTA, arrowprops=dict(arrowstyle="-", color=TINTA2, lw=0.8))
ax.axhline(100 / 3, color=TINTA2, lw=0.8, ls="--")
ax.text(1, 100 / 3 - 2.2, "sin reserva: 100/3 ≈ 33,3", fontsize=8, color=TINTA2)
ax.set_xlabel("Precio de reserva r", color=TINTA)
ax.set_ylabel("Recaudo promedio del vendedor", color=TINTA)
ax.set_title("Segundo precio, 2 postores, valores U[0, 100]", fontsize=10, color=TINTA, loc="left")
ax.set_xlim(-2, 102); ax.set_ylim(0, 48)
for lado in ("top", "right"):
    ax.spines[lado].set_visible(False)
for lado in ("left", "bottom"):
    ax.spines[lado].set_color(TINTA2)
ax.tick_params(colors=TINTA2, labelsize=8)
ax.grid(axis="y", color=GRILLA, lw=0.6)
ax.legend(frameon=False, fontsize=8, loc="lower left")
fig.tight_layout()
fig.savefig(AQUI / "B3_recaudo_vs_reserva.png")
print("Figura guardada: B3_recaudo_vs_reserva.png")
