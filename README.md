<div align="center">
  <img src="./Logo.jpg" alt="Logo ReseñAlA SV" width="150"/>
  <h1>RESEÑAIA 2.0 — ReseñAlA SV</h1>
  <p><strong>Sistema inteligente de análisis de reseñas y opiniones para negocios locales en El Salvador</strong></p>
  <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python"/>
  <img src="https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" alt="Streamlit"/>
  <img src="https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white" alt="SQLite"/>
</div>

---

## Descripción del proyecto

**RESEÑAIA 2.0** es una aplicación desarrollada en Python que transforma opiniones de clientes en información útil para la toma de decisiones empresariales. Combina procesamiento de lenguaje natural, aprendizaje automático y análisis léxico para clasificar sentimientos e identificar aspectos específicos de la experiencia del cliente.

La aplicación permite ingresar manualmente comentarios procedentes de diferentes medios, como redes sociales, WhatsApp o encuestas, organizar las opiniones por negocio y generar estadísticas e informes empresariales desde una interfaz web local.

## Problemática

Los pequeños negocios reciben comentarios de sus clientes que pueden resultar difíciles de organizar e interpretar manualmente. Esto dificulta reconocer patrones de satisfacción, identificar problemas recurrentes y priorizar mejoras en productos y servicios.

RESEÑAIA propone centralizar estas opiniones y automatizar su análisis, manteniendo la posibilidad de revisar y corregir los resultados mediante intervención humana.

## Objetivos

### Objetivo general

Desarrollar un sistema inteligente de análisis de opiniones que facilite la identificación de fortalezas y oportunidades de mejora en los negocios locales.

### Objetivos específicos

- Clasificar opiniones en sentimientos positivos, negativos, neutros y mixtos.
- Combinar un modelo de aprendizaje automático con reglas lingüísticas.
- Identificar aspectos relevantes según el sector empresarial.
- Almacenar y consultar opiniones mediante una base de datos relacional.
- Permitir la revisión humana de las clasificaciones sin eliminar el resultado original.
- Presentar estadísticas, recomendaciones e informes descargables.

## Funcionalidades principales

| Módulo | Funcionalidades |
| --- | --- |
| Dashboard | Indicadores generales, distribución de sentimientos, evolución temporal, comparación de negocios, aspectos y alertas. |
| Analizar reseñas | Selección de negocio, análisis de sentimiento y aspectos, consulta de puntuaciones y coincidencias léxicas, almacenamiento opcional. |
| Negocios | Registro, búsqueda, filtrado, edición, desactivación y reactivación de negocios. |
| Historial | Consulta de opiniones, filtros, paginación, revisión humana y exportación CSV. |
| Reportes | Informes generales o individuales, filtros temporales, resumen ejecutivo, recomendaciones y exportaciones PDF, Excel y CSV. |

Los sectores disponibles son general, restaurante, comercio, hotel, inmobiliaria y servicios.

## Funcionamiento de la inteligencia artificial

### Procesamiento de texto

El sistema normaliza las opiniones mediante operaciones de limpieza y tokenización para facilitar su interpretación por los motores de análisis.

### Aprendizaje automático

El modelo supervisado utiliza TF-IDF para representar características de palabras y caracteres como valores numéricos y regresión logística para estimar puntuaciones de las cuatro clases de sentimiento. El entrenamiento utiliza un dataset etiquetado y el modelo se almacena mediante Joblib para reutilizarlo sin entrenarlo en cada ejecución.

### Análisis léxico

El motor léxico utiliza palabras clave y expresiones almacenadas en SQLite, con reglas para interpretar negaciones e intensificadores. Considera vocabulario general y específico del sector.

### Clasificación híbrida adaptativa

El clasificador combina los resultados de ambos motores mediante ponderaciones que se ajustan según la evidencia léxica. Cuando detecta condiciones de incertidumbre o desacuerdo, puede señalar la opinión para revisión humana.

La puntuación híbrida expresa el resultado combinado de los motores; no equivale a la exactitud estadística del modelo.

### Análisis por aspectos

El sistema identifica valoraciones relacionadas con aspectos como atención, servicio, comida, precio, calidad, limpieza, ubicación, habitación, instalaciones, comunicación, construcción y seguridad, según corresponda al sector.

Por ejemplo, una opinión como «La comida estuvo deliciosa, pero el servicio fue lento» expresa una valoración mixta y permite distinguir una fortaleza en comida y una oportunidad de mejora en servicio.

### Categorías de sentimiento

| Categoría | Significado | Ejemplo |
| --- | --- | --- |
| Positivo | Valoración favorable. | Excelente atención. |
| Negativo | Valoración desfavorable. | El servicio fue lento. |
| Neutro | Información sin valoración clara. | El negocio abre a las ocho. |
| Mixto | Valoraciones favorables y desfavorables en una misma opinión. | Buena comida, pero precios elevados. |

**Sin clasificar** es un estado de registro contemplado en las consultas y estadísticas, no una quinta clase del modelo. Los ejemplos ilustran el significado de cada categoría y no garantizan una predicción específica.

## Arquitectura del sistema

La aplicación separa la interfaz, la lógica de análisis y el almacenamiento de datos.

```mermaid
flowchart TD
    U[Usuario] --> UI[Interfaz Streamlit]
    UI --> S[Servicio de análisis]
    S --> P[Procesamiento de texto]
    P --> ML[Modelo de aprendizaje automático]
    P --> L[Motor léxico]
    ML --> H[Clasificador híbrido]
    L --> H
    S --> A[Análisis por aspectos]
    H --> R[Resultado de análisis]
    A --> R
    R --> UI
    R -->|Guardar opinión| DB[(SQLite)]
    DB --> E[Estadísticas y reportes]
    E --> UI
    UI -->|Gestión y revisión| DB
```

## Tecnologías utilizadas

| Tecnología | Aplicación |
| --- | --- |
| Python | Lógica principal y procesamiento de datos. |
| Streamlit | Interfaz web interactiva. |
| SQLite | Almacenamiento relacional local. |
| Scikit-learn | TF-IDF, regresión logística y clasificación. |
| Pandas y NumPy | Manipulación y análisis de datos. |
| Joblib | Persistencia del modelo entrenado. |
| Altair | Visualización de estadísticas. |
| ReportLab | Generación de informes PDF. |
| Openpyxl | Generación de archivos Excel. |
| CSV (biblioteca estándar) | Exportación de registros. |

Las dependencias del proyecto se encuentran en `requirements.txt`.

## Estructura del proyecto

```text
ResenaALA-SV/
├── data/
│   ├── dataset.csv
│   └── resenaia.db
├── models/
│   └── modelo_sentimientos.joblib
├── src/
│   ├── analisis_lexico.py
│   ├── aspectos.py
│   ├── clasificador.py
│   ├── database.py
│   ├── estadisticas.py
│   ├── exportaciones.py
│   ├── modelo.py
│   ├── negocios.py
│   ├── procesamiento.py
│   ├── reportes.py
│   ├── resenas.py
│   ├── servicio_analisis.py
│   ├── semillas.py
│   ├── ampliar_vocabulario.py
│   ├── migrar_database.py
│   └── verificar_dataset.py
├── ui/
│   ├── app.py
│   ├── componentes.py
│   ├── dashboard.py
│   ├── analisis.py
│   ├── negocios.py
│   ├── historial.py
│   └── reportes.py
├── Logo.jpg
├── README.md
├── requirements.txt
└── .gitignore
```

La carpeta `src` contiene la lógica del sistema y herramientas auxiliares de mantenimiento; `ui` contiene la interfaz; `data` almacena los datos y `models` el modelo entrenado. El manual de usuario en PDF acompaña la entrega académica en el repositorio.

## Instalación y ejecución

### Requisitos previos

- Python en una versión compatible con las dependencias y el modelo entrenado.
- Git, si se desea clonar el repositorio.
- Navegador web.

### 1. Obtener el proyecto

Descargar el repositorio desde GitHub mediante **Code > Download ZIP**, extraerlo y abrir una terminal en la carpeta raíz `ResenaALA-SV`.

### 2. Crear y activar un entorno virtual

En Windows, desde CMD:

```cmd
python -m venv venv
venv\Scripts\activate.bat
```

### 3. Instalar las dependencias

```cmd
python -m pip install -r requirements.txt
```

### 4. Verificar los archivos de datos

Comprobar que existen `data/resenaia.db`, `data/dataset.csv` y `models/modelo_sentimientos.joblib`. La base de datos distribuida debe conservar su estructura actualizada. No es necesario volver a entrenar el modelo para utilizar la aplicación.

### 5. Iniciar la aplicación

```cmd
python -m streamlit run ui/app.py
```

Abrir en el navegador la dirección local indicada por Streamlit, normalmente `http://localhost:8501`.

## Guía rápida de uso

1. Ingresar a **Negocios** y registrar un establecimiento.
2. Abrir **Analizar reseñas**, seleccionar el negocio e introducir una opinión.
3. Seleccionar **Analizar opinión** para consultar el resultado o **Analizar y guardar** para conservarlo.
4. Consultar el **Historial** y realizar una revisión humana cuando sea necesario.
5. Visualizar los indicadores en el **Dashboard**.
6. Acceder a **Reportes**, seleccionar los filtros, generar el informe y descargarlo en el formato deseado.

Para instrucciones detalladas y capturas de pantalla, consultar el manual de usuario incluido en la entrega.

## Base de datos

SQLite almacena los negocios, las opiniones, las categorías de sentimiento, el vocabulario léxico, las configuraciones, los aspectos detectados y las coincidencias léxicas.

Las relaciones entre tablas permiten conservar el historial por negocio. La desactivación de un negocio impide nuevos análisis asociados a él sin eliminar sus opiniones anteriores. La revisión humana conserva el sentimiento original y registra el sentimiento corregido, que se utiliza en las estadísticas vigentes.

## Validación y limitaciones

El desarrollo incluyó pruebas de los motores de análisis, almacenamiento, gestión de negocios, estadísticas, reportes, exportaciones y navegación entre pantallas.

- El sistema no recopila automáticamente opiniones de plataformas externas; el ingreso es manual.
- El rendimiento del modelo depende de la calidad, cantidad y representatividad de los datos de entrenamiento.
- El sarcasmo, la ambigüedad y las expresiones no conocidas pueden producir errores de clasificación.
- Las correcciones humanas no reentrenan automáticamente el modelo ni modifican el análisis original por aspectos.
- Las recomendaciones empresariales se generan mediante reglas y son orientativas. Una muestra reducida no permite establecer conclusiones generales confiables.
- La versión presentada funciona localmente; no constituye un servicio web público multiusuario.

## Futuras mejoras

- Ampliar y diversificar el dataset de entrenamiento.
- Mejorar la interpretación de expresiones locales y comentarios complejos.
- Evaluar el modelo con datos independientes y representativos.
- Incorporar mecanismos de importación de opiniones y explorar un despliegue web.

## Integrantes del equipo

| Nombre completo | Carnet |
| --- | --- |
| Ingrid Patricia García | `SMTR001624` |
| Anderson Daniel Portillo Yesca | `SMTR048725` |
| William Josué González Lizama | `SMTR048825` |
| Christopher Obed García Zelaya | `SMTR123025` |

---

<div align="center">
  <strong>Universidad Gerardo Barrios</strong><br/>
  Técnico en Ingeniería en Sistemas y Redes Informáticas<br/>
  Programación Computacional III — Tercer cómputo, 2026
</div>
