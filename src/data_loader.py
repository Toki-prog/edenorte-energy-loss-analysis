import pandas as pd
from pathlib import Path
pd.options.display.float_format = '{:,.2f}'.format

MESES_MAP = {
    "Enero": 1,
    "Febrero": 2,
    "Marzo": 3,
    "Abril": 4,
    "Mayo": 5,
    "Junio": 6,
    "Julio": 7,
    "Agosto": 8,
    "Septiembre": 9,
    "Octubre": 10,
    "Noviembre": 11,
    "Diciembre": 12,
}


def load_edenorte(raw_path: str | Path | None = None) -> pd.DataFrame:
    """Carga, limpia, valida y guarda el CSV procesado de Edenorte."""
    base_dir = Path(__file__).resolve().parent.parent
    processed_dir = base_dir / "data" / "processed"
    processed_dir.mkdir(parents=True, exist_ok=True)

    if raw_path is None:
        csvs = sorted((base_dir / "data" / "raw").glob("*.csv"))
        if len(csvs) != 1:
            raise ValueError(f"Se esperaba 1 CSV en data/raw/ y hay {len(csvs)}. Indica raw_path.")
        raw_path = csvs[0]

    df = pd.read_csv(raw_path, delimiter=";", encoding="latin-1")

    # Limpiando columnas
    df.columns = df.columns.str.strip()

    # Removiendo las columnas sin nombre / sobrantes
    df = df[["Mes", "Año", "Energía comprada", "Energía facturada"]]
    df = df.dropna(how="all").copy()  # filas totalmente vacías
    if df.isna().any().any():
        raise ValueError("Hay valores faltantes en el CSV.")

    # Cambiando dtype
    for col in ["Energía comprada", "Energía facturada"]:
        df[col] = (
            df[col]
            .astype(str)
            .str.strip()
            .str.replace(",", "", regex=False)
            .astype(float)
        )

    # Creando la columna fecha
    df["mes_num"] = df["Mes"].str.strip().map(MESES_MAP)
    if df["mes_num"].isna().any():
        raise ValueError("Hay nombres de meses no reconocidos en 'Mes'.")
    if df[["Energía comprada", "Energía facturada"]].isna().any().any():
        raise ValueError("Hay valores de energía no numéricos.")
    if (df["Energía comprada"] <= 0).any():
        raise ValueError("La energía comprada debe ser mayor que cero.")
    df["Año"] = df["Año"].astype(int)

    df["Fecha"] = pd.to_datetime(
        df["Año"].astype(str) + "-" + df["mes_num"].astype(int).astype(str) + "-01"
    )
    df = df.sort_values("Fecha").reset_index(drop=True)

    # Validación de duplicados
    if df["Fecha"].duplicated().any():
        raise ValueError("Existen fechas duplicadas.")
    esperadas = pd.date_range(df["Fecha"].min(), df["Fecha"].max(), freq="MS")
    faltantes = esperadas.difference(df["Fecha"])
    if len(faltantes):
        raise ValueError(f"Faltan meses: {list(faltantes.strftime('%Y-%m'))}")

    # Guardando DataFrame procesado
    output_path = processed_dir / "edenorte_clean.csv"
    df.to_csv(output_path, index=False, encoding="utf-8")

    return df