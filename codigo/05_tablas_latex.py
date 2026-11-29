# Autor: Andy Donato Mendoza Flores
# Código de matrícula: 2024200509B
# Tema 72 del temario (Unidad II): Riesgo de los criptoactivos frente a los activos financieros peruanos
# Fecha de extracción: 2026-11-22
"""
05_tablas_latex.py  ·  Tablas del artículo en formato LaTeX (APA 7)

Qué hace este script:
  Lee las tablas que produjo 04_analisis.py (salidas/tabla1..12 .csv) y escribe
  articulo/tablas/tabla1..12 .tex con booktabs: decimales con punto, signo menos
  tipográfico, valores p "<0.001" y estrellas de significancia.
  No calcula nada nuevo: solo da formato a las cifras ya obtenidas.
"""

# ---------------------------------------------------------------------------
# Bloque 1. Librerías y rutas
# ---------------------------------------------------------------------------
import math
import pandas as pd
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SALIDAS = RAIZ / "salidas"
DESTINO = RAIZ / "articulo" / "tablas"
DESTINO.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------------------
# Bloque 2. Funciones de formato
# ---------------------------------------------------------------------------
def esc(texto):
    """Escapa los caracteres especiales de LaTeX en etiquetas de texto."""
    return str(texto).replace("\\", "").replace("$", r"\$").replace("%", r"\%").replace("&", r"\&").replace("_", r"\_")


def num(x, d=2):
    """Número con d decimales, miles separados por espacio fino y signo menos tipográfico."""
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "---"
    s = f"{abs(x):,.{d}f}".replace(",", r"\,")
    return ("$-$" if x < 0 and round(abs(x), d) != 0 else "") + s


def pval(p):
    return "$<$0.001" if p < 0.001 else f"{p:.3f}"


def estrellas(p):
    return "***" if p < 0.01 else "**" if p < 0.05 else "*" if p < 0.10 else ""


def fecha(texto):
    a, m, d = str(texto)[:10].split("-")
    return f"{d}-{m}-{a}"


def guardar(nombre, columnas, cabecera, filas):
    # APA 7: encabezados de columna centrados (la primera columna queda a la izquierda)
    celdas = cabecera.split(" & ")
    cabecera = " & ".join([celdas[0]] + [r"\multicolumn{1}{c}{" + c + "}" for c in celdas[1:]])
    lineas = [r"\begin{tabular}{" + columnas + "}", r"\toprule", cabecera + r" \\", r"\midrule"]
    lineas += filas
    lineas += [r"\bottomrule", r"\end{tabular}"]
    (DESTINO / f"{nombre}.tex").write_text("\n".join(lineas) + "\n", encoding="utf-8")
    print(f"{nombre}.tex  ({len(filas)} filas)")


# ---------------------------------------------------------------------------
# Bloque 3. Una tabla .tex por cada CSV
# ---------------------------------------------------------------------------
# Tabla 1. Descriptivos
t = pd.read_csv(SALIDAS / "tabla1_descriptivos.csv", index_col=0)
filas = [f"{esc(a)} & {int(r['N'])} & {num(r['media_%'], 3)} & {num(r['desv_est_%'], 3)} & "
         f"{num(r['minimo_%'])} & {num(r['maximo_%'])} & {num(r['asimetria'])} & "
         f"{num(r['curtosis_exceso'])} & {num(r['JB'], 1)}{estrellas(r['p_JB'])} & "
         f"{num(r['ADF'])}{estrellas(r['p_ADF'])} \\\\" for a, r in t.iterrows()]
guardar("tabla1", "lrrrrrrrrr",
        r"Activo & $N$ & \makecell{Media\\(\%)} & \makecell{D.E.\\(\%)} & \makecell{Mín.\\(\%)} & "
        r"\makecell{Máx.\\(\%)} & Asim. & \makecell{Curt.\\exc.} & JB & ADF", filas)

# Tabla 2. Riesgo-retorno (dos paneles)
t = pd.read_csv(SALIDAS / "tabla2_riesgo_retorno.csv", index_col=0)
filas = [r"\multicolumn{6}{l}{\textit{Panel A. Retorno y riesgo total}} \\"]
filas += [f"{esc(a)} & {num(r['retorno_anual_%'])} & {num(r['volatilidad_anual_%'])} & "
          f"{num(r['sharpe_anual'], 3)} & {num(r['max_drawdown_%'])} & {fecha(r['fecha_minimo'])} \\\\"
          for a, r in t.iterrows()]
filas += [r"\midrule", r"\multicolumn{6}{l}{\textit{Panel B. Riesgo de pérdida diaria (\%)}} \\",
          r"Activo & VaR 95 & CVaR 95 & VaR 99 & CVaR 99 & VaR 99 normal \\", r"\midrule"]
filas += [f"{esc(a)} & {num(r['VaR95_hist_%'])} & {num(r['CVaR95_hist_%'])} & {num(r['VaR99_hist_%'])} & "
          f"{num(r['CVaR99_hist_%'])} & {num(r['VaR99_normal_%'])} \\\\" for a, r in t.iterrows()]
guardar("tabla2", "lrrrrr",
        r"Activo & \makecell{Retorno\\anual (\%)} & \makecell{Volatilidad\\anual (\%)} & "
        r"\makecell{Ratio de\\Sharpe} & \makecell{Máxima\\caída (\%)} & \makecell{Fecha del\\mínimo}", filas)

# Tabla 3. Correlaciones
t = pd.read_csv(SALIDAS / "tabla3_correlaciones.csv", index_col=0)
filas = [f"{esc(par)} & {num(r['pearson'], 3)} & {pval(r['p_pearson'])} & "
         f"{num(r['spearman'], 3)} & {pval(r['p_spearman'])} \\\\" for par, r in t.iterrows()]
guardar("tabla3", "lrrrr", r"Par de activos & Pearson & Valor $p$ & Spearman & Valor $p$", filas)

# Tabla 4. CAPM
t = pd.read_csv(SALIDAS / "tabla4_capm.csv", index_col=0)
filas = [f"{esc(a)} & {num(r['alfa_anual_%'])} & {pval(r['p_alfa'])} & {num(r['beta'], 3)} & "
         f"{num(r['ee_beta_NW'], 3)} & {pval(r['p_beta=0'])} & {pval(r['p_beta=1'])} & "
         f"{num(r['R2'], 3)} & {int(r['N'])} \\\\" for a, r in t.iterrows()]
guardar("tabla4", "lrrrrrrrr",
        r"Activo & \makecell{$\hat{\alpha}$ anual\\(\%)} & \makecell{Valor $p$\\($\alpha=0$)} & "
        r"$\hat{\beta}$ & \makecell{E.E.\\Newey-West} & \makecell{Valor $p$\\($\beta=0$)} & "
        r"\makecell{Valor $p$\\($\beta=1$)} & $R^2$ & $N$", filas)

# Tabla 5. Beta por subperiodos
t = pd.read_csv(SALIDAS / "tabla5_beta_subperiodos.csv")
filas, previo = [], None
for _, r in t.iterrows():
    etiqueta = r["subperiodo"] if r["subperiodo"] != previo else ""
    if previo is not None and etiqueta:
        filas.append(r"\addlinespace")
    previo = r["subperiodo"]
    filas.append(f"{etiqueta} & {esc(r['activo'])} & {num(r['beta'], 3)} & {num(r['ee_beta_NW'], 3)} & "
                 f"{pval(r['p_beta=0'])} & {num(r['R2'], 3)} & {num(r['correlacion'], 3)} & "
                 f"{num(r['volatilidad_anual_%'])} & {int(r['N'])} \\\\")
guardar("tabla5", "llrrrrrrr",
        r"Subperiodo & Activo & $\hat{\beta}$ & \makecell{E.E.\\Newey-West} & \makecell{Valor $p$\\($\beta=0$)} & "
        r"$R^2$ & \makecell{Correlación\\con la BVL} & \makecell{Volatilidad\\anual (\%)} & $N$", filas)

# Tabla 6. Diversificación
t = pd.read_csv(SALIDAS / "tabla6_diversificacion.csv")
filas, previo = [], None
for _, r in t.iterrows():
    etiqueta = esc(r["cripto"]) if r["cripto"] != previo else ""
    if previo is not None and etiqueta:
        filas.append(r"\addlinespace")
    previo = r["cripto"]
    filas.append(f"{etiqueta} & {num(r['peso_cripto_%'], 0)} & {num(r['retorno_anual_%'])} & "
                 f"{num(r['volatilidad_anual_%'])} & {num(r['sharpe_anual'], 3)} & {num(r['VaR95_hist_%'])} & "
                 f"{num(r['CVaR95_hist_%'])} & {num(r['max_drawdown_%'])} \\\\")
guardar("tabla6", "lrrrrrrr",
        r"Criptoactivo & \makecell{Peso\\(\%)} & \makecell{Retorno\\anual (\%)} & \makecell{Volatilidad\\anual (\%)} & "
        r"\makecell{Ratio de\\Sharpe} & \makecell{VaR 95\\(\%)} & \makecell{CVaR 95\\(\%)} & \makecell{Máxima\\caída (\%)}",
        filas)

# Tabla 7. Validación Yahoo Finance vs CoinGecko
t = pd.read_csv(SALIDAS / "tabla7_validacion_coingecko.csv", index_col=0)
filas = [f"{esc(a)} & {int(r['N_dias'])} & {num(r['dif_abs_media_%'], 3)} & {num(r['dif_abs_mediana_%'], 3)} & "
         f"{num(r['dif_abs_maxima_%'], 2)} & {num(r['corr_precios'], 4)} & {num(r['corr_retornos'], 4)} & "
         f"{num(r['cap_inicio_miles_mill_US$'], 1)} & {num(r['cap_final_miles_mill_US$'], 1)} & "
         f"{num(r['var_cap_%'], 1)} \\\\" for a, r in t.iterrows()]
guardar("tabla7", "lrrrrrrrrr",
        r"Activo & Días & \makecell{Dif. abs.\\media (\%)} & \makecell{Dif. abs.\\mediana (\%)} & "
        r"\makecell{Dif. abs.\\máxima (\%)} & \makecell{Corr.\\precios} & \makecell{Corr.\\retornos} & "
        r"\makecell{Cap. inicial\\(mm US\$)} & \makecell{Cap. final\\(mm US\$)} & \makecell{Var. cap.\\(\%)}", filas)

# Tabla 8. Liquidez anual
t = pd.read_csv(SALIDAS / "tabla8_liquidez_anual.csv")
filas = [f"{int(r['año'])} & {num(r['monto_BVL_prom_diario_mill_S/'], 1)} & "
         f"{num(r['volumen_BTC_prom_diario_mill_S/'], 0)} & {num(r['volumen_ETH_prom_diario_mill_S/'], 0)} & "
         f"{int(r['dias_habiles_BVL'])} & {num(r['veces_BTC_sobre_BVL'], 1)} \\\\" for _, r in t.iterrows()]
guardar("tabla8", "lrrrrr",
        r"Año & \makecell{Monto negociado\\BVL} & \makecell{Volumen\\BTC} & \makecell{Volumen\\ETH} & "
        r"\makecell{Días hábiles\\BVL} & \makecell{Volumen BTC /\\monto BVL (veces)}", filas)

# Tabla 9. Igualdad de varianzas
t = pd.read_csv(SALIDAS / "tabla9_igualdad_varianzas.csv", index_col=0)
filas = [f"{esc(c)} & {num(r['razon_varianzas'], 2)} & {num(r['estadistico_W'], 2)} & {pval(r['p_valor'])} \\\\"
         for c, r in t.iterrows()]
guardar("tabla9", "lrrr", r"Comparación & \makecell{Razón de\\varianzas} & \makecell{Estadístico\\$W$} & Valor $p$", filas)

# Tabla 10. Tipo de cambio por las dos vías (API vs scraping)
t = pd.read_csv(SALIDAS / "tabla10_validacion_tc.csv", index_col=0)
filas = [f"{esc(a)} & {int(r['N_dias'])} & {fecha(r['desde'])} a {fecha(r['hasta'])} & "
         f"{int(r['dentro_redondeo_N'])} ({num(r['dentro_redondeo_%'], 1)}\\,\\%) & "
         f"{num(r['dif_abs_media'], 5)} & {num(r['dif_abs_maxima'], 4)} & {num(r['corr_niveles'], 6)} \\\\"
         for a, r in t.iterrows()]
guardar("tabla10", "lrcrrrr",
        r"Serie & Días & Periodo & \makecell{Dentro del redondeo\\($\le$ 0.0005)} & "
        r"\makecell{Dif. abs.\\media} & \makecell{Dif. abs.\\máxima} & \makecell{Corr.\\niveles}", filas)

# Tabla 11. Fuentes de datos, vías y observaciones
t = pd.read_csv(SALIDAS / "tabla11_fuentes_datos.csv", index_col=0)
filas = [f"{esc(f)} & {esc(r['via'])} & {esc(r['series'])} & \\texttt{{{esc(r['variable_guia'])}}} & "
         f"{int(r['observaciones'])} & {fecha(r['desde'])} a {fecha(r['hasta'])} \\\\"
         for f, r in t.iterrows()]
guardar("tabla11", "lllllc",
        r"Fuente & Vía & Series & Variable & Obs. & Periodo con dato", filas)

# Tabla 12. Frontera eficiente (BVL, BTC y ETH)
t = pd.read_csv(SALIDAS / "tabla12_frontera_eficiente.csv", index_col=0)
filas = [f"{esc(p)} & {num(r['w_BVL_%'], 0)} & {num(r['w_BTC_%'], 0)} & {num(r['w_ETH_%'], 0)} & "
         f"{num(r['retorno_anual_%'])} & {num(r['volatilidad_anual_%'])} & {num(r['sharpe_anual'], 3)} & "
         f"{num(r['max_drawdown_%'])} \\\\" for p, r in t.iterrows()]
guardar("tabla12", "lrrrrrrr",
        r"Portafolio & \makecell{BVL\\(\%)} & \makecell{BTC\\(\%)} & \makecell{ETH\\(\%)} & "
        r"\makecell{Retorno\\anual (\%)} & \makecell{Volatilidad\\anual (\%)} & \makecell{Ratio de\\Sharpe} & "
        r"\makecell{Máxima\\caída (\%)}", filas)

# Participación media de BTC (para la nota de la Tabla 7)
t7 = pd.read_csv(SALIDAS / "tabla7_validacion_coingecko.csv", index_col=0)
print("\nParticipación media de BTC en BTC+ETH (%):", round(t7.iloc[0]["participacion_BTC_en_BTC+ETH_media_%"], 1))
print("\nEjemplo, tabla4.tex:\n" + (DESTINO / "tabla4.tex").read_text(encoding="utf-8"))
