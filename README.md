<p align="center">
  <img src="assets/banner.png" alt="RACM — Web Scraping: Extracción Dual & PostgreSQL" width="100%" />
</p>

# 🕷️ Web Scraping — Extracción Dual (Python & Node.js) con PostgreSQL

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat&logo=python&logoColor=white)
![BeautifulSoup](https://img.shields.io/badge/BeautifulSoup4-HTML%20Parser-4B8BBE?style=flat)
![Node.js](https://img.shields.io/badge/Node.js-Cheerio-339933?style=flat&logo=nodedotjs&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-psycopg-336791?style=flat&logo=postgresql&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

Proyecto práctico de **Web Scraping** con implementación dual en **Python** (`requests` + `BeautifulSoup4` + `psycopg`) y **JavaScript / Node.js** (`fetch` + `cheerio`). Extrae catálogos de productos con paginación automática, normaliza precios a formato textual y numérico, exporta resultados a **JSON** y persiste los registros mediante operaciones `UPSERT` en **PostgreSQL**.

---

## 🌟 Características Principales

- **Scraper Principal en Python (`scraper-python.py`):**
  - Descarga controlada de páginas HTML con cabeceras HTTP estándar y pausas configurables entre peticiones.
  - Recorrido automático de paginación (`li.next a`) con límite configurable (`max_paginas`).
  - Limpieza y normalización de precios (`normalizar_precio_texto` y `convertir_precio_numerico`).
  - Exportación estructurada a `catalogo_peluches.json`.
  - Persistencia en **PostgreSQL** creando la tabla `peluches_disney` automáticamente y aplicando `INSERT ... ON CONFLICT (url) DO UPDATE`.
- **Scraper Alternativo en Node.js (`scraper-javascript.js`):**
  - Implementación asíncrona moderna utilizando `fetch` con `AbortSignal.timeout` y parseo DOM mediante **Cheerio**.
  - Exportación limpia a formato JSON (`salida_js.json`).
- **Automatización en Windows (`ejecutar_scraper.bat`):**
  - Script batch listo para ejecución programada (Task Scheduler) con detección automática de `.venv` y registro de salida en `scraper.log`.

---

## 📂 Estructura del Proyecto

```text
Scraping/
├── assets/
│   └── banner.png               # Banner visual del proyecto
├── scraper-python.py            # Scraper completo en Python con exportación JSON y PostgreSQL
├── scraper-javascript.js        # Scraper ligero en Node.js con Cheerio
├── ejecutar_scraper.bat         # Lanzador automatizado con logging para Windows
├── catalogo_peluches.json       # Muestra de salida JSON generada
├── package.json                 # Dependencias de Node.js (cheerio, ts-node)
├── .gitignore                   # Exclusiones de Git
├── .gitattributes               # Normalización de saltos de línea
├── LICENSE                      # Licencia MIT
└── README.md                    # Documentación del proyecto
```

---

## ⚙️ Instalación y Ejecución

### Versión Python
1. Instalar dependencias:
   ```bash
   pip install requests beautifulsoup4 psycopg[binary]
   ```
2. Configurar la cadena de conexión PostgreSQL (`dsn`) en `scraper-python.py` y ejecutar:
   ```bash
   python scraper-python.py
   ```
   O bien utilizar `ejecutar_scraper.bat` en Windows.

### Versión Node.js
1. Instalar dependencias:
   ```bash
   npm install
   ```
2. Ejecutar el scraper:
   ```bash
   node scraper-javascript.js
   ```

---

## 📝 Autor y Licencia

Desarrollado por **Roberto Alejandro Chagra Martínez**.  
Distribuido bajo la licencia **MIT**. Consulta el archivo `LICENSE` para más información.
