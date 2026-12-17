# Taller L · Parte A (Punto 6): choques en el EGC de 4 sectores
# Usa una COPIA del modelo (modelo_egc_copia.py = semana13_egc/02_modelo_egc.py sin las 5 líneas
# finales que guardan CSV en datos/). No modifica nada del repositorio.
# Cada choque parte SIEMPRE del base (no se acumulan).

from __future__ import annotations

import contextlib
import io
import sys
from pathlib import Path

import numpy as np
import pandas as pd

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
with contextlib.redirect_stdout(io.StringIO()):          # silencia las tablas que imprime el modelo
    import modelo_egc_copia as m

S, base = m.S, m.base
pct = lambda a, b: 100 * (a / b - 1)


def balanza_divisas(eq: dict, p: dict) -> float:
    """Mercado de divisas (el que se omite por la ley de Walras), en dólares del año base.
    Entradas: exportaciones netas de transables a precio mundial + exportaciones de SERV / e + ahorro externo.
    Salidas: importaciones (insumos + consumo) a precio mundial."""
    T = [s for s in S if m.TRANSABLE[s]]
    entradas = sum(p["pw"][s] * eq["export"][s] for s in T)
    entradas += sum(eq["P"][s] * p["E_nt"][s] for s in m.NT) / eq["e"] + p["F"]
    salidas = p["pw"]["IMP"] * eq["importaciones"]
    return entradas - salidas


def diagnostico(nombre: str, eq: dict, p: dict) -> dict:
    return {
        "escenario": nombre,
        "max |residuo| (IPC, SERV, trabajo)": float(np.max(np.abs(eq["residuos"]))),
        "residuo mercado de divisas (Walras)": balanza_divisas(eq, p),
        "residuo divisas / importaciones": balanza_divisas(eq, p) / eq["importaciones"],
        "IPC": eq["ipc"],
        "desempleo": eq["desempleo"],
        "suma empleo / Lbar": eq["L"].sum() / p["Lbar"],
    }


# %% A1. Base: convergencia y réplica de la MCS
eq0 = m.resolver(base)
mcs = m.mcs
# El consumo de la MCS (columna "Demanda interna") no incluye el impuesto al consumo: comparamos P·C sin él.
replica = pd.DataFrame({
    "producción modelo": eq0["X"], "producción MCS": base["X0"],
    "salarios modelo (w·L)": eq0["w"] * eq0["L"], "salarios MCS": mcs.loc["Trabajo", S],
    "capital modelo (rK)": eq0["rK"], "capital MCS": mcs.loc["Capital", S],
    "consumo modelo (P·C)": eq0["C"][S] * eq0["P"], "consumo MCS": mcs.loc[S, "Demanda interna"],
})
replica["máx dif. relativa"] = np.max(np.abs(np.column_stack([
    replica.iloc[:, 0] / replica.iloc[:, 1] - 1, replica.iloc[:, 2] / replica.iloc[:, 3] - 1,
    replica.iloc[:, 4] / replica.iloc[:, 5] - 1, replica.iloc[:, 6] / replica.iloc[:, 7] - 1])), axis=1)
print("A1. Base: e = %.8f, w = %.8f, P_SERV = %.8f, IPC = %.8f" % (eq0["e"], eq0["w"], eq0["P"]["SERV"], eq0["ipc"]))
print(replica.round(3).to_string())
replica.to_csv(AQUI / "A1_replica_mcs.csv", encoding="utf-8-sig")


# %% A2. Choques, uno a la vez desde el base
choques = {
    "(i) pw AGRO x1.20": m.escenario(pw={"AGRO": base["pw"]["AGRO"] * 1.20}),
    "(ii) A AGRO x0.95": m.escenario(A={"AGRO": base["A"]["AGRO"] * 0.95}),
    "(iii) F x0.5": m.escenario(F=base["F"] * 0.5),
}
# comprobación: escenario() copia, así que el base no cambia
assert base["pw"]["AGRO"] == 1.0 and np.isclose(m.resolver(base)["e"], 1.0)

resultados = {"base": eq0}
for nombre, p in choques.items():
    resultados[nombre] = m.resolver(p)

diag = pd.DataFrame([diagnostico("base", eq0, base)] +
                    [diagnostico(k, resultados[k], choques[k]) for k in choques]).set_index("escenario")
print("\nA4. Diagnóstico de convergencia y Walras")
print(diag.to_string(float_format=lambda x: f"{x:.3e}"))
diag.to_csv(AQUI / "A4_diagnostico.csv", encoding="utf-8-sig")


# %% A3. Tablas por choque
def variables(eq: dict) -> dict:
    d = {
        "tasa de cambio real e (= e·P*/IPC, P*=IPC=1)": eq["e"],
        "precio relativo SERV / transables (P_SERV/e)": eq["P"]["SERV"] / eq["e"],
        "salario real w/IPC": eq["w"] / eq["ipc"],
        "bienestar: gasto interno real Y/IPC": eq["Y"] / eq["ipc"],
        "PIB real (valor agregado a precios base)": eq["VA"].sum(),
    }
    for s in S:
        d[f"producción real {s} (valor agregado)"] = eq["VA"][s]
    for s in S:
        d[f"producción bruta {s} (X)"] = eq["X"][s]
    return d


def factores(eq: dict, p: dict) -> dict:
    d = {}
    for s in S:
        d[f"empleo {s}"] = eq["L"][s]
    for s in S:
        d[f"capital {s} (cantidad, Kbar)"] = p["Kbar"][s]
    for s in S:
        d[f"renta real del capital {s} (rK/IPC)"] = eq["rK"][s] / eq["ipc"]
    for s in S:
        d[f"precio del valor agregado {s} (PVA)"] = eq["PVA"][s]
    return d


v0 = variables(eq0)
tablas = []
for nombre, p in choques.items():
    v1 = variables(resultados[nombre])
    t = pd.DataFrame({"valor base": v0, "valor nuevo": v1})
    t["cambio %"] = pct(t["valor nuevo"], t["valor base"])
    if nombre.startswith("(i)"):
        f0, f1 = factores(eq0, base), factores(resultados[nombre], p)
        tf = pd.DataFrame({"valor base": f0, "valor nuevo": f1})
        tf["cambio %"] = pct(tf["valor nuevo"], tf["valor base"])
        t = pd.concat([t, tf])
    t.insert(0, "choque", nombre)
    tablas.append(t)
    print(f"\nA3. {nombre}")
    print(t.drop(columns="choque").round(4).to_string())

todo = pd.concat(tablas).rename_axis("variable").reset_index()
todo.to_csv(AQUI / "A3_choques.csv", index=False, encoding="utf-8-sig")

# Resultado base (niveles) para guardar
pd.Series(v0 | factores(eq0, base)).rename("base").to_csv(AQUI / "A1_resultado_base.csv", encoding="utf-8-sig")

# Comparación con las funciones del propio curso (resumen y comparar) para cada choque
for nombre in choques:
    r = m.resumen(resultados[nombre], eq0)
    c = m.comparar(resultados[nombre], eq0)
    print(f"\nFunciones del curso, {nombre}:\n{r.to_string()}\n{c.to_string()}")
    r.to_csv(AQUI / f"A3_resumen_curso_{nombre.split()[0].strip('()')}.csv", encoding="utf-8-sig")
    c.to_csv(AQUI / f"A3_comparar_curso_{nombre.split()[0].strip('()')}.csv", encoding="utf-8-sig")

# %% Datos extra para A5: demanda de SERV y participación del gasto
e1 = resultados["(i) pw AGRO x1.20"]
extra = pd.DataFrame({
    "base": {"ingreso Y": eq0["Y"], "consumo SERV (cantidad)": eq0["C"]["SERV"],
             "consumo IND (cantidad)": eq0["C"]["IND"], "consumo IMP (cantidad)": eq0["C"]["IMP"],
             "exportaciones netas IND": eq0["export"]["IND"], "exportaciones netas AGRO": eq0["export"]["AGRO"],
             "importaciones (volumen)": eq0["importaciones"], "P_SERV": eq0["P"]["SERV"],
             "precio interno AGRO (e·pw)": eq0["P"]["AGRO"]},
    "choque (i)": {"ingreso Y": e1["Y"], "consumo SERV (cantidad)": e1["C"]["SERV"],
                   "consumo IND (cantidad)": e1["C"]["IND"], "consumo IMP (cantidad)": e1["C"]["IMP"],
                   "exportaciones netas IND": e1["export"]["IND"], "exportaciones netas AGRO": e1["export"]["AGRO"],
                   "importaciones (volumen)": e1["importaciones"], "P_SERV": e1["P"]["SERV"],
                   "precio interno AGRO (e·pw)": e1["P"]["AGRO"]},
})
extra["cambio %"] = pct(extra["choque (i)"], extra["base"])
print("\nA5. Detalle del choque (i)\n", extra.round(4).to_string())
extra.to_csv(AQUI / "A5_detalle_choque_i.csv", encoding="utf-8-sig")
