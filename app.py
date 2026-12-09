"""Tarea 4 UNAD | Tablero de centrales eléctricas (Dataset B)."""
from pathlib import Path
import numpy as np
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import streamlit as st
from scipy.stats import ttest_ind

st.set_page_config(page_title="Centrales eléctricas | EDA", page_icon="⚡", layout="wide")
sns.set_theme(style="whitegrid")
CSV_PATH = Path(__file__).parent / "global_power_plant_database.csv"

@st.cache_data(show_spinner="Cargando centrales eléctricas…")
def load_data():
    return pd.read_csv(CSV_PATH)

st.title("⚡ Centrales eléctricas del mundo: capacidad y tecnologías")
st.caption("Global Power Plant Database · Análisis exploratorio de datos de la Tarea 3 · UNAD")
if not CSV_PATH.exists():
    st.error("Falta el archivo **global_power_plant_database.csv** junto a app.py. Agrega el CSV original utilizado en la Tarea 3 al repositorio de GitHub.")
    st.stop()
try:
    df = load_data()
except Exception as exc:
    st.error(f"No se pudo abrir el archivo CSV: {exc}")
    st.stop()
required = {'capacity_mw', 'fuel1', 'country_long', 'estimated_generation_gwh'}
missing = required - set(df.columns)
if missing:
    st.error(f"Faltan columnas requeridas en el CSV: {', '.join(sorted(missing))}")
    st.stop()

# Se conservan los valores originales del CSV; los nombres visibles se traducen.
labels_fuel = {
    'Hydro': 'Hidroeléctrica', 'Solar': 'Solar', 'Wind': 'Eólica',
    'Coal': 'Carbón', 'Gas': 'Gas', 'Oil': 'Petróleo',
    'Nuclear': 'Nuclear', 'Biomass': 'Biomasa', 'Waste': 'Residuos',
    'Geothermal': 'Geotérmica', 'Storage': 'Almacenamiento',
    'Cogeneration': 'Cogeneración', 'Petcoke': 'Coque de petróleo',
    'Other': 'Otras', 'Wave and Tidal': 'Olas y mareas',
    'Sin dato': 'Sin dato'
}
def nombre_fuel(valor):
    return labels_fuel.get(valor, valor)

# Incluimos la categoría faltante para no excluir 3 centrales sin fuel1.
df['fuente_filtro'] = df['fuel1'].fillna('Sin dato')

# Filtros interactivos: afectan la tabla, las métricas y las gráficas.
st.sidebar.header("Explorar los datos")
fuels = sorted(df['fuente_filtro'].unique().tolist(), key=nombre_fuel)
selected_fuels = st.sidebar.multiselect(
    'Fuente de generación', fuels, default=fuels, format_func=nombre_fuel
)
country_options = ['Todos los países'] + sorted(df['country_long'].dropna().unique().tolist())
country = st.sidebar.selectbox('País', country_options)
max_capacity = float(df['capacity_mw'].max())
capacity_limit = st.sidebar.slider('Capacidad máxima por central (MW)', min_value=1, max_value=int(np.ceil(max_capacity)), value=int(np.ceil(max_capacity)), step=1)
st.sidebar.caption('Los filtros actualizan los resultados de las secciones Explorar, Gráficos y Hallazgos.')

subset = df[df['fuente_filtro'].isin(selected_fuels) & df['capacity_mw'].le(capacity_limit)].copy()
if country != 'Todos los países':
    subset = subset[subset['country_long'] == country]

view = st.tabs(['🔎 Exploración de datos', '📊 Visualizaciones', '🧪 Validación estadística', '💡 Hallazgos'])
with view[0]:
    st.subheader('Exploración de datos')
    st.write('Ajusta los filtros para consultar la cantidad y capacidad de las centrales registradas.')
    count = len(subset)
    avg = subset['capacity_mw'].mean()
    sd = subset['capacity_mw'].std()
    total = subset['capacity_mw'].sum()
    columns = st.columns(4)
    columns[0].metric('Centrales encontradas', f'{count:,}')
    columns[1].metric('Capacidad promedio', f'{avg:,.1f} MW' if count else 'Sin datos')
    columns[2].metric('Desviación estándar', f'{sd:,.1f} MW' if count > 1 else 'No calculable')
    columns[3].metric('Capacidad total', f'{total:,.0f} MW')
    tabla = subset[['country_long', 'name', 'fuente_filtro', 'capacity_mw', 'estimated_generation_gwh']].copy()
    tabla['fuente_filtro'] = tabla['fuente_filtro'].map(nombre_fuel)
    tabla = tabla.rename(columns={
        'country_long':'País', 'name':'Central', 'fuente_filtro':'Tecnología',
        'capacity_mw':'Capacidad (MW)', 'estimated_generation_gwh':'Generación estimada (GWh)'
    })
    st.dataframe(tabla, use_container_width=True, hide_index=True)

with view[1]:
    st.subheader('Visualizaciones interactivas')
    if subset.empty:
        st.info('No hay centrales para estos filtros. Prueba ampliar el rango o cambiar la tecnología.')
    else:
        a,b = st.columns(2)
        with a:
            counts = subset['fuente_filtro'].value_counts()
            counts.index = [nombre_fuel(x) for x in counts.index]
            fig, ax = plt.subplots(figsize=(8, 5))
            sns.barplot(x=counts.values, y=counts.index, color='#2676A8', ax=ax)
            ax.set(title='Cantidad de centrales por tecnología', xlabel='Número de centrales', ylabel='Tecnología')
            fig.tight_layout(); st.pyplot(fig); plt.close(fig)
        with b:
            fig, ax = plt.subplots(figsize=(8, 5))
            sns.boxplot(x=subset['capacity_mw'], color='#74ACCA', ax=ax)
            ax.set(title='Distribución de la capacidad de las centrales', xlabel='Capacidad instalada (MW)', ylabel='')
            fig.tight_layout(); st.pyplot(fig); plt.close(fig)
            st.caption('Las centrales de mayor tamaño comprimen la caja hacia cero. No son necesariamente errores de registro.')
        filtered_scatter = subset[['capacity_mw', 'estimated_generation_gwh']].dropna()
        if not filtered_scatter.empty:
            fig, ax = plt.subplots(figsize=(10, 5))
            sns.scatterplot(data=filtered_scatter, x='capacity_mw', y='estimated_generation_gwh', alpha=.35, s=24, ax=ax)
            ax.set(title='Capacidad instalada y generación estimada', xlabel='Capacidad instalada (MW)', ylabel='Generación estimada (GWh)')
            fig.tight_layout(); st.pyplot(fig); plt.close(fig)
        else:
            st.info('No hay registros de generación estimada para el gráfico de relación.')
        grouped = subset.groupby('fuente_filtro')['capacity_mw'].sum().sort_values(ascending=False)
        grouped.index = [nombre_fuel(x) for x in grouped.index]
        fig, ax = plt.subplots(figsize=(10, 5))
        sns.barplot(x=grouped.values, y=grouped.index, color='#E5A347', ax=ax)
        ax.set(title='Capacidad total registrada por tecnología', xlabel='Capacidad instalada total (MW)', ylabel='Tecnología')
        fig.tight_layout(); st.pyplot(fig); plt.close(fig)

with view[2]:
    st.subheader('Validación estadística: centrales de carbón y gas')
    st.write('En la Tarea 3 comparamos la capacidad instalada de las centrales de carbón y gas utilizando una prueba t de Welch para dos grupos independientes.')
    coal = df.loc[df['fuel1'].eq('Coal'), 'capacity_mw'].dropna()
    gas = df.loc[df['fuel1'].eq('Gas'), 'capacity_mw'].dropna()
    if len(coal)>1 and len(gas)>1:
        t, p = ttest_ind(coal, gas, equal_var=False)
        m1,m2=st.columns(2)
        m1.metric('Capacidad media en carbón', f'{coal.mean():,.1f} MW')
        m2.metric('Capacidad media en gas', f'{gas.mean():,.1f} MW')
        st.write('**Pregunta:** ¿las capacidades promedio de las centrales de carbón y gas son diferentes?')
        st.write('**Hipótesis nula (H₀):** las capacidades promedio de ambos grupos son iguales.')
        st.write('**Hipótesis alternativa (H₁):** las capacidades promedio de ambos grupos son distintas.')
        st.caption(f'Prueba de Welch · t = {t:.2f} · p = {p:.2e} · umbral de decisión = 0,05')
        if p < .05:
            st.success('Los datos muestran una diferencia estadísticamente significativa entre las capacidades promedio de los grupos comparados. Esto no demuestra que la tecnología cause esa diferencia.')
        else:
            st.info('Con esta prueba no se encontró evidencia estadística suficiente de diferencia en las capacidades promedio.')
        st.caption('La prueba reproduce la comparación global de la Tarea 3, por eso se calcula sobre el dataset completo y no cambia con los filtros de exploración.')
    else:
        st.warning('No hay suficientes datos para calcular la prueba.')

with view[3]:
    st.subheader('Hallazgos para la toma de decisiones')
    st.info('El texto resume el conjunto completo del estudio. Los dos gráficos de esta pestaña sí responden a los filtros seleccionados.')
    st.markdown('''
**¿Qué analicé?**

Se estudió una base internacional de centrales eléctricas que identifica su ubicación, tecnología principal y capacidad de generación. La finalidad fue comprender cómo se distribuyen las instalaciones y por qué contar centrales no es lo mismo que conocer cuánta electricidad podrían producir.

**¿Qué encontré?**

En el conjunto original hay numerosas centrales hidroeléctricas, solares y eólicas. Sin embargo, las tecnologías tienen tamaños muy distintos: varias instalaciones pequeñas pueden aportar menos capacidad que una sola central grande. También encontramos que una gran parte de las centrales tiene capacidades relativamente bajas, mientras que algunas muy grandes elevan el promedio general. Además, se encontró una relación estadística fuerte (0,91) entre la capacidad instalada y la generación estimada. Esto significa que las centrales de mayor capacidad suelen presentar valores más altos de generación estimada. Sin embargo, esta relación no demuestra causalidad: aumentar la capacidad instalada no garantiza automáticamente una mayor producción de electricidad. También influyen las horas de operación, la disponibilidad de los equipos y las condiciones del recurso energético.

**¿Qué significa?**

Para comparar tecnologías es necesario analizar tanto cuántas centrales hay como la suma de su capacidad. Una central puede tener mucha capacidad y generar menos de lo esperado debido a mantenimiento, disponibilidad del combustible o condiciones naturales. Las comparaciones entre años requieren precaución, porque la base no contiene la misma cantidad de registros en todos los periodos.

**¿Qué se recomendaría?**

Para decisiones de planeación energética conviene revisar capacidad total, tamaño de las centrales y tecnología antes de extraer conclusiones. También se recomienda verificar la calidad de los datos y contrastar las cifras estimadas con información real de operación. Este tablero describe los registros disponibles; no representa por sí solo la totalidad del sistema eléctrico mundial.
''')
    if not subset.empty:
        col1,col2=st.columns(2)
        counts=subset['fuente_filtro'].value_counts().head(6)
        counts.index = [nombre_fuel(x) for x in counts.index]
        with col1:
            fig,ax=plt.subplots(figsize=(7,4))
            sns.barplot(x=counts.values,y=counts.index,color='#277BA8',ax=ax)
            ax.set(title='¿Cuántas centrales hay por tecnología?',xlabel='Cantidad de centrales',ylabel='Tecnología')
            fig.tight_layout(); st.pyplot(fig);plt.close(fig)
        totals=subset.groupby('fuente_filtro')['capacity_mw'].sum().sort_values(ascending=False).head(6)
        totals.index = [nombre_fuel(x) for x in totals.index]
        with col2:
            fig,ax=plt.subplots(figsize=(7,4))
            sns.barplot(x=totals.values,y=totals.index,color='#E5A347',ax=ax)
            ax.set(title='¿Qué tecnologías suman más capacidad?',xlabel='Capacidad total (MW)',ylabel='Tecnología')
            fig.tight_layout(); st.pyplot(fig);plt.close(fig)
    st.caption('Fuente: Global Power Plant Database (World Resources Institute / Kaggle). Interpretaciones basadas en la Tarea 3; no extrapolar a todas las centrales del mundo.')
