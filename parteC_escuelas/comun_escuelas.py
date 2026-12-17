# Taller L · Parte C: funciones comunes.
# Replica la ciudad de figuras/semana15_emparejamiento/02_escuelas_simuladas.py con el MISMO orden de
# llamadas al generador aleatorio, e importa los algoritmos ORIGINALES de emparejamiento.py.
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

AQUI = Path(__file__).resolve().parent
# Esta carpeta debe estar en la raíz del repositorio del curso. emparejamiento.py está en
# semana15_emparejamiento/ (repositorio oficial) o en figuras/semana15_emparejamiento/ (algunas copias).
_RAIZ = AQUI.parents[1]
ORIG = next((d for d in (_RAIZ / "semana15_emparejamiento", _RAIZ / "figuras" / "semana15_emparejamiento")
             if (d / "emparejamiento.py").exists()), None)
if ORIG is None:
    raise FileNotFoundError("No encuentro emparejamiento.py: ponga esta carpeta en la raíz del repositorio del curso.")
sys.path.insert(0, str(ORIG))
from emparejamiento import aceptacion_diferida, boston, envidia_justificada  # noqa: E402,F401

N_EST, N_COL = 600, 8
SEMILLA_0 = 15          # repetición k usa la semilla 15 + k; k = 0 reproduce el script original


def ciudad(semilla: int) -> dict:
    """Misma construcción y mismo orden de sorteos que el script original."""
    rng = np.random.default_rng(semilla)
    colegios = [f"C{j}" for j in range(1, N_COL + 1)]
    calidad = np.linspace(1.2, -0.6, N_COL)
    cupos = {c: int(k) for c, k in zip(colegios, rng.integers(60, 90, N_COL))}
    pos_col = rng.uniform(0, 10, (N_COL, 2))
    pos_est = rng.uniform(0, 10, (N_EST, 2))
    dist = np.linalg.norm(pos_est[:, None, :] - pos_col[None, :, :], axis=2)
    utilidad = calidad[None, :] - 0.25 * dist + rng.normal(0, 0.8, (N_EST, N_COL))
    estudiantes = [f"E{i:03d}" for i in range(N_EST)]
    orden_completo = {e: [colegios[j] for j in np.argsort(-utilidad[i])] for i, e in enumerate(estudiantes)}
    hermano = rng.random((N_EST, N_COL)) < 0.04
    cerca = dist <= np.sort(dist, axis=1)[:, [1]]
    loteria = rng.random(N_EST)
    prioridad = {}
    for j, c in enumerate(colegios):
        puntaje = 2 * hermano[:, j] + 1 * cerca[:, j] + loteria
        prioridad[c] = [estudiantes[i] for i in np.argsort(-puntaje)]
    u_sofisticado = rng.random(N_EST)       # = el sorteo `rng.random(N_EST) < PARTE_SOFISTICADA` del original
    return dict(colegios=colegios, cupos=cupos, estudiantes=estudiantes, orden=orden_completo,
                hermano=hermano, cerca=cerca, prioridad=prioridad, u=u_sofisticado)


def preferencias(c: dict, largo: int):
    """Listas verdaderas truncadas a LARGO y demanda de primeras opciones (como en el original)."""
    pv = {e: c["orden"][e][:largo] for e in c["estudiantes"]}
    demanda = pd.Series([p[0] for p in pv.values()]).value_counts().reindex(c["colegios"]).fillna(0)
    return pv, demanda


def reporte_estrategico(c, pref_verdad, demanda, e, i):
    """Copia literal de la regla del original: si mi 1ª opción está sobredemandada y no tengo prioridad, la bajo al final."""
    p = list(pref_verdad[e])
    primera = c["colegios"].index(p[0])
    sobredemandada = demanda[p[0]] > c["cupos"][p[0]]
    sin_prioridad = not (c["hermano"][i, primera] or c["cerca"][i, primera])
    if sobredemandada and sin_prioridad:
        p = p[1:] + p[:1]
    return p


def rango(asig, pref_verdad, e, largo):
    """Igual que el original: posición en la lista VERDADERA; sin asignar = LARGO + 1."""
    s = asig[e]
    return pref_verdad[e].index(s) + 1 if s in pref_verdad[e] else largo + 1


def media(x):
    x = np.asarray(x, dtype=float)
    return float(np.mean(x)) if x.size else np.nan
