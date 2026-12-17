# Taller L · Parte C (Punto 17): Boston con familias sofisticadas, muchas repeticiones.
# Ciudad y algoritmos: ver comun_escuelas.py (réplica exacta del script original + emparejamiento.py original).
# Repetición k usa la semilla 15 + k  ->  k = 0 reproduce exactamente 02_escuelas_simuladas.py.
# Todas las configuraciones usan las MISMAS ciudades y el MISMO sorteo u (sofisticada si u < PARTE):
# las comparaciones entre configuraciones son pareadas.
from __future__ import annotations

import time

import numpy as np
import pandas as pd

from comun_escuelas import (AQUI, N_EST, SEMILLA_0, aceptacion_diferida, boston, ciudad,
                            envidia_justificada, media, preferencias, rango, reporte_estrategico)

REPETICIONES = 200
PARTES = [0.0, 0.4, 0.8, 0.95, 1.0]
LARGOS = [3, 5]

filas = []
t0 = time.time()
for k in range(REPETICIONES):
    c = ciudad(SEMILLA_0 + k)
    est, prio, cupos = c["estudiantes"], c["prioridad"], c["cupos"]
    for largo in LARGOS:
        pv, demanda = preferencias(c, largo)
        bo_sinc = boston(pv, prio, cupos)
        da_sinc = aceptacion_diferida(pv, prio, cupos)
        r_bo_sinc = np.array([rango(bo_sinc, pv, e, largo) for e in est])
        r_da_sinc = np.array([rango(da_sinc, pv, e, largo) for e in est])
        env_da_sinc = len(envidia_justificada(da_sinc, pv, prio, cupos))
        estrategico = {e: reporte_estrategico(c, pv, demanda, e, i) for i, e in enumerate(est)}
        cambia = np.array([estrategico[e] != pv[e] for e in est])     # a quién le aplica la regla estratégica
        for parte in PARTES:
            sof = c["u"] < parte
            rep = {e: (estrategico[e] if sof[i] else pv[e]) for i, e in enumerate(est)}
            bo = boston(rep, prio, cupos)
            da = aceptacion_diferida(rep, prio, cupos)
            r_bo = np.array([rango(bo, pv, e, largo) for e in est])
            r_da = np.array([rango(da, pv, e, largo) for e in est])
            sin_asig = np.array([bo[e] is None for e in est])
            en_1a = np.array([bo[e] == pv[e][0] for e in est])
            en_2a = np.array([bo[e] == pv[e][1] for e in est])
            pares = envidia_justificada(bo, pv, prio, cupos)
            idx = {e: i for i, e in enumerate(est)}
            env_sof = sum(sof[idx[e]] for e, _ in pares)
            ing, so = r_bo[~sof], r_bo[sof]
            cs, nr = sof & cambia, ~sof & cambia          # sofisticadas que SÍ juegan / ingenuas "arriesgadas"
            sn, nn = sof & ~cambia, ~sof & ~cambia        # resto (reportan igual con o sin sofisticación)
            filas.append({
                "rep": k, "semilla": SEMILLA_0 + k, "LARGO": largo, "PARTE_SOFISTICADA": parte,
                "n sofisticadas": int(sof.sum()),
                "% sofisticadas que cambian su lista": 100 * media(cambia[sof]) if sof.any() else np.nan,
                "envidias justificadas Boston": len(pares),
                "envidias por familia ingenua": (len(pares) - env_sof) / (~sof).sum() if (~sof).any() else np.nan,
                "envidias por familia sofisticada": env_sof / sof.sum() if sof.any() else np.nan,
                "% sin asignar Boston": 100 * sin_asig.mean(),
                "% sin asignar ingenuas": 100 * media(sin_asig[~sof]) if (~sof).any() else np.nan,
                "% sin asignar sofisticadas": 100 * media(sin_asig[sof]) if sof.any() else np.nan,
                "puesto ingenuas Boston": media(ing),
                "puesto sofisticadas Boston": media(so),
                "ventaja sofisticadas Boston": media(ing) - media(so) if (sof.any() and (~sof).any()) else np.nan,
                "puesto todos Boston": r_bo.mean(),
                "ganancia por jugar (sofisticadas: sincero - estratégico)": media(r_bo_sinc[sof] - so) if sof.any() else np.nan,
                "pérdida ingenuas por los estrategas (estratégico - sincero)": media(ing - r_bo_sinc[~sof]) if (~sof).any() else np.nan,
                # Mecanismo
                "puesto sofisticadas que cambian": media(r_bo[cs]) if cs.any() else np.nan,
                "% sofisticadas que cambian admitidas en su 2a opción (la 'segura')": 100 * media(en_2a[cs]) if cs.any() else np.nan,
                "puesto ingenuas arriesgadas": media(r_bo[nr]) if nr.any() else np.nan,
                "% ingenuas arriesgadas admitidas en su 1a opción": 100 * media(en_1a[nr]) if nr.any() else np.nan,
                "puesto sofisticadas que no cambian": media(r_bo[sn]) if sn.any() else np.nan,
                "puesto ingenuas que no cambiarían": media(r_bo[nn]) if nn.any() else np.nan,
                # Referencia Gale-Shapley (estudiantes proponen)
                "envidias GS sinceros": env_da_sinc,
                "envidias GS con los mismos reportes": len(envidia_justificada(da, pv, prio, cupos)),
                "puesto todos GS sinceros": r_da_sinc.mean(),
                "puesto todos GS con los mismos reportes": r_da.mean(),
                "ganancia por mentir en GS (sofisticadas: sincero - con la misma mentira)":
                    media(r_da_sinc[sof] - r_da[sof]) if sof.any() else np.nan,
                "% sofisticadas mejor en GS con todos mintiendo": 100 * media(r_da[sof] < r_da_sinc[sof]) if sof.any() else np.nan,
                "% sofisticadas peor en GS con todos mintiendo": 100 * media(r_da[sof] > r_da_sinc[sof]) if sof.any() else np.nan,
            })
    if k == 0:
        v = pd.DataFrame(filas).query("LARGO == 5")
        v0, v4 = v.query("PARTE_SOFISTICADA == 0").iloc[0], v.query("PARTE_SOFISTICADA == 0.4").iloc[0]
        print("Verificación rep 0 (semilla 15, LARGO 5) contra el script original "
              "[original: envidias Boston sinceros 235; con 40 %: 253, ingenuas 2.22, sofisticadas 1.83]:",
              v0["envidias justificadas Boston"], v4["envidias justificadas Boston"],
              round(v4["puesto ingenuas Boston"], 2), round(v4["puesto sofisticadas Boston"], 2), flush=True)
    if (k + 1) % 20 == 0:
        print(f"  {k + 1}/{REPETICIONES} repeticiones ({time.time() - t0:.0f} s)", flush=True)

crudo = pd.DataFrame(filas)
crudo.to_csv(AQUI / "C_repeticiones_crudo.csv", index=False, encoding="utf-8-sig")

metricas = [c for c in crudo.columns if c not in ("rep", "semilla", "LARGO", "PARTE_SOFISTICADA")]
g = crudo.groupby(["LARGO", "PARTE_SOFISTICADA"])[metricas]
mm, ss, nn = g.mean(), g.std(ddof=1), g.count()
pd.concat({"media": mm, "desv": ss, "n válidas": nn}, axis=1).to_csv(AQUI / "C_resumen_media_desv.csv", encoding="utf-8-sig")


def fmt(m, s, dec=3):
    return "no aplica" if pd.isna(m) else f"{m:.{dec}f} ({s:.{dec}f})"


# %% C2-C3: tabla de Boston
tabla = []
for (largo, parte) in mm.index:
    m_, s_ = mm.loc[(largo, parte)], ss.loc[(largo, parte)]
    tabla.append({
        "LARGO": largo, "PARTE_SOFISTICADA": parte,
        "envidias justificadas": fmt(m_["envidias justificadas Boston"], s_["envidias justificadas Boston"], 1),
        "envidias por estudiante": fmt(m_["envidias justificadas Boston"] / N_EST, s_["envidias justificadas Boston"] / N_EST),
        "puesto ingenuas": fmt(m_["puesto ingenuas Boston"], s_["puesto ingenuas Boston"]),
        "puesto sofisticadas": fmt(m_["puesto sofisticadas Boston"], s_["puesto sofisticadas Boston"]),
        "ventaja (ing - sof)": fmt(m_["ventaja sofisticadas Boston"], s_["ventaja sofisticadas Boston"]),
        "ganancia por jugar vs. todos sinceros": fmt(m_["ganancia por jugar (sofisticadas: sincero - estratégico)"],
                                                     s_["ganancia por jugar (sofisticadas: sincero - estratégico)"]),
        "puesto de todas": fmt(m_["puesto todos Boston"], s_["puesto todos Boston"]),
        "% sin asignar": fmt(m_["% sin asignar Boston"], s_["% sin asignar Boston"], 2),
    })
tabla = pd.DataFrame(tabla)
tabla.to_csv(AQUI / "C2_tabla_boston.csv", index=False, encoding="utf-8-sig")
pd.set_option("display.width", 250)
pd.set_option("display.max_columns", 30)
print(f"\nC2-C3. Boston, media (desv. est.) en {REPETICIONES} repeticiones")
print(tabla.to_string(index=False))

# %% C4: mecanismo y referencia GS (medias)
mec_cols = ["% sofisticadas que cambian su lista",
            "% sofisticadas que cambian admitidas en su 2a opción (la 'segura')", "puesto sofisticadas que cambian",
            "% ingenuas arriesgadas admitidas en su 1a opción", "puesto ingenuas arriesgadas",
            "puesto sofisticadas que no cambian", "puesto ingenuas que no cambiarían",
            "envidias por familia ingenua", "envidias por familia sofisticada",
            "% sin asignar ingenuas", "% sin asignar sofisticadas",
            "pérdida ingenuas por los estrategas (estratégico - sincero)"]
mm[mec_cols].to_csv(AQUI / "C4_mecanismo.csv", encoding="utf-8-sig")
print("\nC4. Mecanismo de Boston (medias)")
print(mm[mec_cols].round(3).T.to_string())

gs_cols = ["envidias GS sinceros", "envidias GS con los mismos reportes", "puesto todos GS sinceros",
           "puesto todos GS con los mismos reportes", "puesto todos Boston",
           "ganancia por mentir en GS (sofisticadas: sincero - con la misma mentira)",
           "% sofisticadas mejor en GS con todos mintiendo", "% sofisticadas peor en GS con todos mintiendo"]
mm[gs_cols].to_csv(AQUI / "C4_referencia_gs.csv", encoding="utf-8-sig")
print("\nC4. Referencia Gale-Shapley (medias)")
print(mm[gs_cols].round(3).T.to_string())

# %% C4: comparaciones pareadas (mismas ciudades)
par = []
for largo in LARGOS:
    d = crudo[crudo.LARGO == largo]
    piv = lambda col: d.pivot(index="rep", columns="PARTE_SOFISTICADA", values=col)
    env, ven = piv("envidias justificadas Boston"), piv("ventaja sofisticadas Boston")
    gan, tod = piv("ganancia por jugar (sofisticadas: sincero - estratégico)"), piv("puesto todos Boston")
    ee = lambda x: x.std(ddof=1) / np.sqrt(x.count())
    for p in PARTES[1:]:
        x = env[p] - env[0.0]
        par.append({"LARGO": largo, "comparación": f"envidias({p}) - envidias(0)", "media": x.mean(), "EE": ee(x),
                    "% ciudades > 0": 100 * (x > 0).mean()})
        x = tod[p] - tod[0.0]
        par.append({"LARGO": largo, "comparación": f"puesto de todas({p}) - puesto de todas(0)", "media": x.mean(),
                    "EE": ee(x), "% ciudades > 0": 100 * (x > 0).mean()})
        x = gan[p]
        par.append({"LARGO": largo, "comparación": f"ganancia por jugar vs. todos sinceros ({p})", "media": x.mean(),
                    "EE": ee(x), "% ciudades > 0": 100 * (x > 0).mean()})
    for p in (0.4, 0.8, 0.95):
        x = ven[p]
        par.append({"LARGO": largo, "comparación": f"ventaja({p})", "media": x.mean(), "EE": ee(x),
                    "% ciudades > 0": 100 * (x > 0).mean()})
    for p in (0.8, 0.95):
        x = ven[p] - ven[0.4]
        par.append({"LARGO": largo, "comparación": f"ventaja({p}) - ventaja(0.4)", "media": x.mean(), "EE": ee(x),
                    "% ciudades > 0": 100 * (x > 0).mean()})
par = pd.DataFrame(par)
par["z"] = par["media"] / par["EE"]
par.to_csv(AQUI / "C4_comparaciones_pareadas.csv", index=False, encoding="utf-8-sig")
print("\nC4. Comparaciones pareadas")
print(par.round(3).to_string(index=False))
env_l = crudo.pivot_table(index=["rep", "PARTE_SOFISTICADA"], columns="LARGO", values="envidias justificadas Boston")
print("\nEnvidias LARGO 5 - LARGO 3 (pareado, todas las PARTE):",
      round((env_l[5] - env_l[3]).mean(), 1), "| % casos con más envidias en LARGO 5:",
      round(100 * ((env_l[5] - env_l[3]) > 0).mean(), 1))

# %% Gráfico de la ventaja
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

AZUL, NARANJA, TINTA, TINTA2, GRILLA = "#257de0", "#f47230", "#191919", "#666666", "#e5e5e5"
fig, ax = plt.subplots(figsize=(7, 4), dpi=200)
for largo, color, marca in [(3, AZUL, "o"), (5, NARANJA, "s")]:
    d = mm.loc[largo]["ventaja sofisticadas Boston"].dropna()
    e95 = (ss.loc[largo]["ventaja sofisticadas Boston"] / np.sqrt(nn.loc[largo]["ventaja sofisticadas Boston"])).loc[d.index]
    ax.fill_between(d.index, d - 1.96 * e95, d + 1.96 * e95, color=color, alpha=0.15, lw=0)
    ax.plot(d.index, d.values, marker=marca, color=color, lw=2, ms=7, mec="white", mew=1.5)
    ax.annotate(f"LARGO = {largo}", xy=(d.index[-1], d.values[-1]), xytext=(6, 0), textcoords="offset points",
                va="center", fontsize=8, color=TINTA)
ax.axhline(0, color=TINTA2, lw=0.8)
ax.set_xticks([0.4, 0.8, 0.95])
ax.set_xlim(0.3, 1.08)
ax.set_xlabel("PARTE_SOFISTICADA (fracción de familias que juegan)", color=TINTA)
ax.set_ylabel("Ventaja (puesto ingenuas − sofisticadas)", color=TINTA)
ax.set_title(f"Boston: ventaja de las familias sofisticadas (media de {REPETICIONES} ciudades, banda IC 95 %)",
             fontsize=9, color=TINTA, loc="left")
for lado in ("top", "right"):
    ax.spines[lado].set_visible(False)
for lado in ("left", "bottom"):
    ax.spines[lado].set_color(TINTA2)
ax.tick_params(colors=TINTA2, labelsize=8)
ax.grid(axis="y", color=GRILLA, lw=0.6)
ax.text(0.31, ax.get_ylim()[0] + 0.005, "Con 0 % no hay sofisticadas y con 100 % no hay ingenuas: la ventaja no aplica.",
        fontsize=7, color=TINTA2)
fig.tight_layout()
fig.savefig(AQUI / "C4_ventaja_vs_parte.png")
print("Figura: C4_ventaja_vs_parte.png", f"| tiempo total {time.time() - t0:.0f} s")
