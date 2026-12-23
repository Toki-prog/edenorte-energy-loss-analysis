# Análisis de pérdidas de energía en Edenorte (2016–2025)

![Python](https://img.shields.io/badge/Python-3.12%2B-blue) ![pandas](https://img.shields.io/badge/pandas-análisis-150458) ![SciPy](https://img.shields.io/badge/SciPy-estadística-8CAAE6) ![Licencia](https://img.shields.io/badge/Licencia-MIT-green)

## Contexto de negocio

La diferencia entre la energía que una distribuidora compra y la que factura es energía que no se convierte en ingresos. Este proyecto analiza 120 meses de Edenorte para responder **si las pérdidas cambian según la época del año y dónde conviene enfocar la atención**.

**Calor:** mayo–octubre · **Fresco:** noviembre–abril

## Resumen ejecutivo

| Pérdida en Calor | Pérdida en Fresco | Brecha (IC 95%) | Exceso anual | Valor a precios de 2025 |
| :---: | :---: | :---: | :---: | :---: |
| **25.58%** | **22.15%** | **3.43 pp** (1.74 a 5.12) | **≈93 millones kWh** | **≈RD$947 millones** (≈US$15 millones) |

**Plan propuesto:** verificar lecturas y circuitos en enero–febrero, hacer mantenimiento en abril, reforzar la fiscalización de mayo a octubre y evaluar resultados al cierre del año.

## Preguntas de negocio

### 1. ¿Se pierde más energía en la temporada de Calor?

**Sí.** La pérdida media es 3.43 puntos porcentuales mayor (IC 95%: 1.74 a 5.12). La mediana también es más alta: 25.86% frente a 22.10%. El tamaño del efecto (d de Cohen = 0.73) es entre medio y grande.

![Distribución Calor vs. Fresco](reports/figures/02_distribucion_calor_vs_fresco.png)

### 2. ¿El patrón se repite a lo largo de los años?

**Sí, en los promedios anuales.** Calor superó a Fresco en los 10 años, con diferencias de 0.8 a 6.5 puntos. No ocurre mes contra mes.

![Brecha anual entre temporadas](reports/figures/04_brecha_anual.png)

![Evolución mensual de pérdidas](reports/figures/01_series_temporal_perdidas.png)

### 3. ¿Qué temporada es menos predecible?

**Fresco.** Su desviación estándar es 5.40, frente a 3.80 en Calor. Una mayor variación hace más difícil anticipar las pérdidas de cada mes y, por tanto, presupuestar ingresos y compra de energía.

### 4. ¿Qué meses conviene priorizar?

**Mayo (29.2%) y marzo (28.9%)** tienen los promedios más altos; les sigue julio (27.4%). Febrero tiene el más bajo (16.9%).

![Pérdida promedio por mes](reports/figures/03_estacionalidad_mensual_promedio.png)

### 5. ¿Cuánta energía y dinero representa la brecha?

Cerca de **93 millones de kWh por año**, unos **RD$947 millones (US$15 millones)** al precio medio de venta de Edenorte en 2025 (RD$10.17 o US¢16.41 por kWh), según el [informe del Ministerio de Energía y Minas](https://mem.gob.do/wp-content/uploads/2026/02/Informe_Desempeno_EEE_diciembre_2025-.pdf).

Es un escenario que aplica precios de 2025 al exceso promedio de 2016–2025. No es una pérdida contable ni un ahorro garantizado.

## Datos

Conjunto "Relación entre energía comprada vs. facturada en kWh, 2016–2025", publicado por EDENORTE en el [Portal de Datos Abiertos de la República Dominicana](https://datos.gob.do/organization/empresa-distribuidora-de-electricidad-del-norte).

- **Periodo:** enero 2016 a diciembre 2025 (120 registros mensuales).
- **Variables:** mes, año, energía comprada y energía facturada (kWh).

## Flujo de trabajo

1. **Limpieza y validación** (`data_loader.py`): tipos, fechas, valores faltantes, duplicados y meses ausentes.
2. **Métricas** (`analysis.py`): kWh perdidos, porcentaje de pérdida y temporada.
3. **Análisis exploratorio** (notebook): distribución, evolución y estacionalidad.
4. **Validación estadística:** supuestos y pruebas de hipótesis.

**Herramientas:** Python, pandas, NumPy, SciPy, Matplotlib, seaborn y Jupyter.

## Metodología

**Métrica:**

```text
pérdida (%) = (energía comprada − energía facturada) / energía comprada × 100
```

| Prueba | Estadístico | p-value | Lectura |
| :--- | :---: | :---: | :--- |
| Shapiro-Wilk (Calor) | 0.9836 | 0.5972 | Sin evidencia contra la normalidad |
| Shapiro-Wilk (Fresco) | 0.9882 | 0.8311 | Sin evidencia contra la normalidad |
| Levene | 7.4180 | 0.0074 | Varianzas distintas |
| Welch *t* | 4.0237 | 0.0001 | Diferencia de medias significativa |
| Mann-Whitney U | 2528 | 0.0001 | Resultado consistente sin suponer normalidad |
| *t* pareada anual (n = 10) | 5.6717 | 0.0003 | Calor mayor en 10 de 10 años |

Los meses forman una serie temporal y pueden no ser independientes. Por eso se añade la prueba *t* pareada sobre los promedios anuales.

## Limitaciones

- La energía comprada menos la facturada no permite separar pérdidas técnicas de no técnicas (fraude, medición, etc.).
- "Calor" y "Fresco" son grupos definidos por calendario. No se usaron datos de temperatura, por lo que no se puede atribuir la brecha al calor.
- Los cambios bruscos entre meses (por ejemplo, febrero y marzo) podrían deberse en parte a desfases entre los ciclos de compra y facturación. Es una hipótesis por verificar.

## Estructura del proyecto

```text
edenorte-energy-loss-analysis/
├── data/
│   ├── raw/                  # CSV original
│   └── processed/            # edenorte_clean.csv
├── notebooks/
│   └── 01_analisis_perdidas_edenorte.ipynb
├── reports/
│   └── figures/              # Gráficas en PNG
├── src/
│   ├── data_loader.py        # Carga, limpieza y validación
│   └── analysis.py           # Métricas y pruebas de hipótesis
├── .gitignore
├── LICENSE
├── requirements.txt
└── README.md
```

## Cómo reproducirlo

Requiere Git y Python 3.12 o superior.

```bash
git clone https://github.com/Toki-prog/edenorte-energy-loss-analysis.git
cd edenorte-energy-loss-analysis
pip install -r requirements.txt
python -c "from src.data_loader import load_edenorte; load_edenorte()"
jupyter notebook notebooks/01_analisis_perdidas_edenorte.ipynb
```

El repositorio debe incluir el CSV original en `data/raw/`, así que no hace falta descargarlo. Para usar una versión nueva, descárgala del [portal de datos abiertos](https://datos.gob.do/organization/empresa-distribuidora-de-electricidad-del-norte) y reemplaza el archivo anterior: la carpeta debe contener un único CSV, con el mismo formato (separado por `;`).

## Autor

**Juan Antonio Perez Crespo**

[GitHub](https://github.com/Toki-prog)

## Licencia

El código se distribuye bajo la [licencia MIT](LICENSE). Los datos pertenecen a su fuente y están sujetos a las condiciones del portal.
