# Centrales eléctricas del mundo — Dashboard interactivo

**Proyecto académico | UNAD | Programación para el análisis de datos | Tarea 4**

Este proyecto comunica en lenguaje accesible los principales resultados del análisis exploratorio del **Global Power Plant Database** desarrollado en la Tarea 3. Permite comparar las centrales según su fuente de generación, país y capacidad instalada.

El tablero incluye filtros interactivos, indicadores de cantidad y capacidad, gráficos de distribución y tecnología, y una comparación estadística de capacidades promedio de centrales de carbón y gas mediante una prueba t de Welch.

## Datos

Se incluye el archivo original `global_power_plant_database.csv` utilizado en la Tarea 3, ubicado en la misma carpeta que `app.py`. La fuente de la actividad es [Global Power Plant Database (Kaggle)](https://www.kaggle.com/datasets/eshaan90/global-power-plant-database) / World Resources Institute.

## Dashboard público

**Enlace de Streamlit:** [COMPLETAR TRAS PUBLICAR]

**Captura de pantalla del dashboard:** Agregar captura del sitio publicado en `captura_dashboard.png` y reemplazar el marcador siguiente:

`![Dashboard en funcionamiento](captura_dashboard.png)`

## Hallazgos principales

- El número de centrales no equivale a la capacidad total de una tecnología.
- Las capacidades instaladas presentan una distribución fuertemente asimétrica.
- Existe una asociación positiva entre capacidad y generación estimada, sin demostrar causalidad.
- La disponibilidad de generación anual es desigual entre años y limita las comparaciones temporales.

## Reproducción local

1. Instalar Python 3.10 o superior.
2. Descargar el repositorio y abrir una terminal en su carpeta.
3. Verificar que `global_power_plant_database.csv` esté junto a `app.py` (ya se incluye en este paquete).
4. Instalar las dependencias: `pip install -r requirements.txt`.
5. Iniciar la aplicación: `streamlit run app.py`.
6. Abrir la dirección local que muestre Streamlit (habitualmente `http://localhost:8501`).

## Publicación

1. Crear un repositorio público en GitHub con `app.py`, `requirements.txt`, `README.md` y el CSV.
2. Ir a [Streamlit Community Cloud](https://share.streamlit.io/) y conectar GitHub.
3. Crear una app apuntando al archivo `app.py` de la rama principal.
4. Comprobar filtros, tablas, gráficos y prueba estadística, copiar la URL pública y documentarla en este README y en el notebook de la Tarea 4.

## Autoría y referencias

Estudiante: Oscar Camacho Pardo. Universidad Nacional Abierta y a Distancia, Especialización en Ciencia de Datos y Analítica. Diciembre de 2026.

- UNAD. (2026). *Guía de aprendizaje, Tarea 4 – Comunicación de resultados mediante dashboard interactivo*.
- Streamlit. (s. f.). *Streamlit documentation*. https://docs.streamlit.io/
- GitHub. (s. f.). *GitHub Docs*. https://docs.github.com/
- McKinney, W. (2022). *Python for data analysis* (3.ª ed.). O'Reilly. https://wesmckinney.com/book/
