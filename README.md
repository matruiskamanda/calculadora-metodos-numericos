Calculadora de Integración y Diferenciación Numérica
Este proyecto es una aplicación web interactiva desarrollada con Streamlit que permite cargar datos experimentales (CSV/Excel) y aplicar métodos numéricos para calcular derivadas e integrales de forma automática.

--Características
Carga de datos: Soporte para archivos .csv y .xlsx.

Integración Numérica:

Método del Trapecio (Acumulativo).

Método de Simpson (Compuesto).

Diferenciación Numérica:

Esquemas de diferencias centrales, hacia adelante, atrás y mixtas.

Validación Analítica: Permite comparar los resultados numéricos con una función simbólica real usando SymPy.

Visualización: Gráficos dinámicos de la señal original y su derivada.

Exportación: Descarga de resultados procesados en CSV y gráficas en PNG.

-- Requisitos previos
Antes de ejecutar la aplicación, asegúrate de tener instalado Python 3.8+ y las siguientes librerías:

Bash
pip install streamlit pandas numpy matplotlib openpyxl sympy

--Instalación y Uso
Clona este repositorio:

Bash
git clone https://github.com/TU_USUARIO/TU_REPOSITORIO.git
cd TU_REPOSITORIO
Ejecuta la aplicación:

Bash
streamlit run app.py
Uso de la interfaz:

Sube tu archivo de datos.

Selecciona las columnas que representan el eje X (independiente) y el eje Y (dependiente).

Opcionalmente, ingresa una función matemática (ej: x\*\*2) para comparar los cálculos numéricos con el valor real.

--Ejemplo de Funcionamiento
La aplicación calcula la derivada y la integral basándose en la geometría de los datos:

--Tecnologías utilizadas
Python: Lenguaje principal.

Streamlit: Framework para la interfaz web.

NumPy & Pandas: Procesamiento de datos y arreglos.

Matplotlib: Generación de gráficos.

SymPy: Cálculo simbólico analítico.

Pasos para subirlo a GitHub:
Si ya tienes una cuenta en GitHub, sigue estos comandos en tu terminal dentro de la carpeta del proyecto:

Inicializa el repositorio: git init

Añade los archivos: git add .

Primer commit: git commit -m "Primer commit: Aplicación funcional"

Crea la rama principal: git branch -M main

Vincula con tu repo de GitHub:
git remote add origin https://github.com/TU_USUARIO/NOMBRE_DEL_REPO.git

Sube los archivos: git push -u origin main
