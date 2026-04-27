import io
from typing import Tuple

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st
import sympy as sp


def load_data(uploaded_file: st.runtime.uploaded_file_manager.UploadedFile) -> pd.DataFrame:
    if uploaded_file.name.lower().endswith(".csv"):
        return pd.read_csv(uploaded_file)
    return pd.read_excel(uploaded_file)


def sanitize_xy(df: pd.DataFrame, x_col: str, y_col: str) -> Tuple[np.ndarray, np.ndarray, pd.DataFrame]:
    data = df[[x_col, y_col]].copy()
    data = data.dropna()
    data = data.sort_values(by=x_col, kind="mergesort")
    x = data[x_col].to_numpy(dtype=float)
    y = data[y_col].to_numpy(dtype=float)
    return x, y, data


def cumulative_trapezoidal(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    if len(x) < 2:
        return np.zeros_like(x, dtype=float)
    dx = np.diff(x)
    area = 0.5 * dx * (y[:-1] + y[1:])
    return np.concatenate([[0.0], np.cumsum(area)])


def simpson_total(x: np.ndarray, y: np.ndarray) -> Tuple[float, str]:
    n = len(x)
    if n < 3:
        return float("nan"), "Simpson requiere al menos 3 puntos."

    dx = np.diff(x)
    if not np.allclose(dx, dx[0]):
        return float("nan"), "Simpson compuesto requiere espaciado uniforme."

    h = dx[0]
    intervals = n - 1
    if intervals % 2 == 0:
        total = (h / 3.0) * (y[0] + y[-1] + 4.0 * y[1:-1:2].sum() + 2.0 * y[2:-2:2].sum())
        return float(total), "OK"

    # Use Simpson on the first n-1 points, trapezoid on the last interval
    y_main = y[:-1]
    total_main = (h / 3.0) * (
        y_main[0]
        + y_main[-1]
        + 4.0 * y_main[1:-1:2].sum()
        + 2.0 * y_main[2:-2:2].sum()
    )
    total_last = 0.5 * h * (y[-2] + y[-1])
    return float(total_main + total_last), "Se aplico Simpson + trapecio en el ultimo intervalo."


def differentiate(x: np.ndarray, y: np.ndarray, scheme: str) -> np.ndarray:
    n = len(x)
    if n == 0:
        return np.array([])
    if n == 1:
        return np.array([0.0])

    dy = np.zeros_like(y, dtype=float)

    if scheme == "forward":
        dy[:-1] = np.diff(y) / np.diff(x)
        dy[-1] = dy[-2]
        return dy
    if scheme == "backward":
        dy[1:] = np.diff(y) / np.diff(x)
        dy[0] = dy[1]
        return dy

    # central or mixed
    dy[1:-1] = (y[2:] - y[:-2]) / (x[2:] - x[:-2])
    dy[0] = (y[1] - y[0]) / (x[1] - x[0])
    dy[-1] = (y[-1] - y[-2]) / (x[-1] - x[-2])
    return dy


st.set_page_config(page_title="Integracion y Diferenciacion Numerica", layout="wide")

st.title("Calculadora de Integracion y Diferenciacion Numerica")
st.write("Carga datos experimentales y aplica metodos numericos para analizar senales o mediciones.")

uploaded_file = st.file_uploader("Sube un archivo CSV o Excel", type=["csv", "xlsx", "xls"])

if uploaded_file is None:
    st.info("Sube un archivo para empezar.")
    st.stop()

df = pd.DataFrame()
try:
    df = load_data(uploaded_file)
except Exception as exc:
    st.error(f"No se pudo leer el archivo: {exc}")
    st.stop()

st.subheader("Vista previa")
st.dataframe(df.head(50), use_container_width=True)

columns = df.columns.tolist()
if len(columns) < 2:
    st.error("El archivo debe tener al menos dos columnas (x e y).")
    st.stop()

col1, col2, col3 = st.columns(3)
with col1:
    x_col = st.selectbox("Columna X", options=columns, index=0)
with col2:
    y_col = st.selectbox("Columna Y", options=columns, index=1)
with col3:
    scheme_label = st.selectbox(
        "Diferenciacion",
        options=["Diferencias centrales", "Adelante", "Atras", "Mixto"],
        index=0,
    )

scheme_map = {
    "Diferencias centrales": "central",
    "Adelante": "forward",
    "Atras": "backward",
    "Mixto": "mixed",
}

x, y, cleaned = sanitize_xy(df, x_col, y_col)

if len(x) < 2:
    st.error("Se necesitan al menos 2 puntos validos para calcular.")
    st.stop()

if np.any(np.diff(x) <= 0):
    st.warning("La columna X debe ser estrictamente creciente. Se ordeno, pero hay valores repetidos.")

st.subheader("Validacion Analitica")
expr_input = st.text_input("Funcion f(x) (ej: x**2)", value="")

real_integral = None
real_note = None
real_values = None
real_derivative = None

if expr_input.strip():
    x_sym = sp.symbols("x")
    try:
        expr = sp.sympify(expr_input, locals={"x": x_sym})
        func = sp.lambdify(x_sym, expr, modules=["numpy"])
        real_values = np.asarray(func(x), dtype=float)

        integral_expr = sp.integrate(expr, (x_sym, float(x[0]), float(x[-1])))
        real_integral = float(sp.N(integral_expr))

        deriv_expr = sp.diff(expr, x_sym)
        deriv_func = sp.lambdify(x_sym, deriv_expr, modules=["numpy"])
        real_derivative = np.asarray(deriv_func(x), dtype=float)
    except Exception as exc:
        real_note = f"No se pudo evaluar la funcion analitica: {exc}"
        st.warning(real_note)

trap_total = float(np.trapz(y, x))
trap_cum = cumulative_trapezoidal(x, y)

simpson_value, simpson_note = simpson_total(x, y)
if simpson_note != "OK":
    st.info(simpson_note)

dy = differentiate(x, y, scheme_map[scheme_label])

st.subheader("Resultados")
result_col1, result_col2, result_col3, result_col4 = st.columns(4)
result_col1.metric("Integral trapezoidal", f"{trap_total:.6g}")
result_col2.metric("Integral Simpson", "N/A" if np.isnan(simpson_value) else f"{simpson_value:.6g}")
result_col3.metric("Puntos", f"{len(x)}")
if real_integral is None:
    result_col4.metric("Valor real", "N/A")
else:
    result_col4.metric("Valor real", f"{real_integral:.6g}")

if real_integral is not None and not np.isnan(simpson_value):
    if np.isclose(real_integral, 0.0):
        err_percent = 0.0 if np.isclose(simpson_value, 0.0) else np.inf
    else:
        err_percent = abs((simpson_value - real_integral) / real_integral) * 100.0
    st.metric("Error relativo porcentual (Simpson vs real)", f"{err_percent:.6g}%")

result_df = pd.DataFrame(
    {
        x_col: x,
        y_col: y,
        "derivada": dy,
        "integral_trap_acum": trap_cum,
    }
)

st.subheader("Tabla de resultados")
st.dataframe(result_df, use_container_width=True)

tab1, tab2 = st.tabs(["Senal", "Derivada"])

with tab1:
    fig1, ax1 = plt.subplots()
    ax1.scatter(x, y, color="#1f77b4", s=30, alpha=0.8, label="Experimental")
    ax1.plot(x, y, color="#1f77b4", linewidth=1, alpha=0.7)
    if real_values is not None:
        ax1.plot(x, real_values, color="#2ca02c", linewidth=2, label="Valor real")
    ax1.set_xlabel(x_col)
    ax1.set_ylabel(y_col)
    ax1.grid(True, alpha=0.3)
    if real_values is not None:
        ax1.legend()
    st.pyplot(fig1, use_container_width=True)

with tab2:
    fig2, ax2 = plt.subplots()
    ax2.plot(x, dy, color="#d62728", linewidth=2, label="Derivada experimental")
    if real_derivative is not None:
        ax2.plot(x, real_derivative, color="#9467bd", linewidth=2, label="Derivada real")
    ax2.set_xlabel(x_col)
    ax2.set_ylabel("derivada")
    ax2.grid(True, alpha=0.3)
    if real_derivative is not None:
        ax2.legend()
    st.pyplot(fig2, use_container_width=True)

st.subheader("Descargas")
csv_buffer = io.StringIO()
result_df.to_csv(csv_buffer, index=False)
st.download_button("Descargar tabla CSV", csv_buffer.getvalue(), file_name="resultados.csv")

png_buffer = io.BytesIO()
fig1.savefig(png_buffer, format="png", dpi=150, bbox_inches="tight")
st.download_button("Descargar grafica PNG", png_buffer.getvalue(), file_name="grafica.png")
