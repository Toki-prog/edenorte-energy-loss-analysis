import pandas as pd
import numpy as np
from scipy import stats


def add_loss_metrics(df: pd.DataFrame) -> pd.DataFrame:
    """Agrega métricas clave de pérdida y la clasificación estacional."""
    df = df.copy()

    # Agregando métricas
    df["perdida_kwh"] = df["Energía comprada"] - df["Energía facturada"]
    df["pct_perdida"] = (df["perdida_kwh"] / df["Energía comprada"]) * 100
    df["temporada"] = np.where(df["mes_num"].between(5, 10), "Calor", "Fresco")

    return df


def run_seasonal_tests(df: pd.DataFrame) -> dict:
    """Valida supuestos y ejecuta pruebas de hipótesis entre Calor y Fresco."""
    calor = df.loc[df["temporada"] == "Calor", "pct_perdida"]
    fresco = df.loc[df["temporada"] == "Fresco", "pct_perdida"]

    resultados = {}

    # 1. Normalidad por cada grupo (Shapiro-Wilk)
    for nombre, datos in [("Calor", calor), ("Fresco", fresco)]:
        stat, p_val = stats.shapiro(datos)
        resultados[f"shapiro_{nombre.lower()}"] = {"stat": float(stat), "p_value": float(p_val)}

    # 2. Homogeneidad de varianzas entre ambos grupos (Levene)
    lev_stat, lev_p = stats.levene(calor, fresco)
    resultados["levene"] = {"stat": float(lev_stat), "p_value": float(lev_p)}

    # 3. Prueba principal (Welch t-test)
    t_stat, t_p = stats.ttest_ind(calor, fresco, equal_var=False)
    resultados["welch_ttest"] = {"stat": float(t_stat), "p_value": float(t_p)}

    # 4. Respaldo no paramétrico (Mann-Whitney U)
    u_stat, u_p = stats.mannwhitneyu(calor, fresco, alternative="two-sided")
    resultados["mann_whitney"] = {"stat": float(u_stat), "p_value": float(u_p)}

    return resultados


def run_annual_paired_test(df: pd.DataFrame) -> dict:
    """Compara los promedios anuales de Calor y Fresco (t pareada)."""
    anual = df.pivot_table(index="Año", columns="temporada", values="pct_perdida").dropna()
    t_stat, p_val = stats.ttest_rel(anual["Calor"], anual["Fresco"])
    return {
        "años": len(anual),
        "años_calor_mayor": int((anual["Calor"] > anual["Fresco"]).sum()),
        "stat": float(t_stat),
        "p_value": float(p_val),
    }


def excess_loss_per_year(df: pd.DataFrame) -> float:
    """kWh anuales que Calor no habría perdido con la tasa agregada de Fresco."""
    totales = df.groupby("temporada")[["perdida_kwh", "Energía comprada"]].sum()
    tasa = totales["perdida_kwh"] / totales["Energía comprada"]
    exceso = (tasa["Calor"] - tasa["Fresco"]) * totales.loc["Calor", "Energía comprada"]
    return float(exceso / df["Año"].nunique())


# Edenorte, promedio enero-diciembre 2025. Fuente: MEM, Informe de Desempeño de las
# Empresas Eléctricas Estatales, diciembre 2025 (secciones 3.5 y 3.8).
PRECIO_VENTA_DOP = 10.17
PRECIO_VENTA_USD = 0.1641


def cohens_d(df: pd.DataFrame) -> float:
    """Tamaño del efecto Calor vs. Fresco (desviación estándar combinada)."""
    g = df.groupby("temporada")["pct_perdida"].agg(["mean", "var", "count"])
    c, f = g.loc["Calor"], g.loc["Fresco"]
    var = ((c["count"] - 1) * c["var"] + (f["count"] - 1) * f["var"]) / (c["count"] + f["count"] - 2)
    return float((c["mean"] - f["mean"]) / var ** 0.5)


def mean_diff_ci(df: pd.DataFrame) -> tuple[float, float]:
    """IC 95% (Welch) de la brecha en puntos porcentuales."""
    grupos = {k: v["pct_perdida"] for k, v in df.groupby("temporada")}
    ci = stats.ttest_ind(grupos["Calor"], grupos["Fresco"], equal_var=False).confidence_interval()
    return float(ci.low), float(ci.high)
