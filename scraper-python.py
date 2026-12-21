import json
import re
import time
from urllib.parse import urljoin
import requests
from bs4 import BeautifulSoup
import psycopg


def obtener_html(url: str) -> str:
    # Solicito la página del catálogo con una cabecera estándar de navegador
    encabezados = {"User-Agent": "Mozilla/5.0"}
    respuesta = requests.get(url, headers=encabezados, timeout=15)
    respuesta.raise_for_status()
    return respuesta.text


def normalizar_precio_texto(texto: str | None) -> str | None:
    if not texto:
        return None

    # Elimino espacios sobrantes alrededor del punto decimal y de los símbolos
    limpio = re.sub(r"\s*\.\s*", ".", texto.strip())
    limpio = re.sub(r"\s+", " ", limpio)
    return limpio.replace("$ ", "$")


def convertir_precio_numerico(texto: str | None) -> float | None:
    if not texto:
        return None

    limpio = normalizar_precio_texto(texto)
    coincidencia = re.search(r"\d+(?:\.\d+)?", limpio.replace(",", ""))
    if not coincidencia:
        return None

    return float(coincidencia.group(0))


def extraer_peluche_con_precio(html: str, url_base: str) -> list[dict]:
    sopa = BeautifulSoup(html, "html.parser")
    resultados = []

    for tarjeta in sopa.select("div.flex-1.gap-2.flex.flex-col"):
        titulo_el = tarjeta.select_one("h3")
        enlace_el = tarjeta.find_parent("a") or tarjeta.select_one("a")
        contenedor_tarjeta = tarjeta.find_parent("section") or tarjeta.parent

        precio_el = None
        if contenedor_tarjeta:
            precio_el = contenedor_tarjeta.find(
                attrs={"data-testid": lambda v: isinstance(v, str) and "price" in v.lower()}
            )
            if not precio_el:
                texto_pesos = contenedor_tarjeta.find(
                    string=lambda t: isinstance(t, str) and "$" in t
                )
                if texto_pesos and hasattr(texto_pesos, "parent"):
                    precio_el = texto_pesos.parent

        href_relativo = enlace_el["href"] if enlace_el and enlace_el.has_attr("href") else None
        url_completa = urljoin(url_base, href_relativo) if href_relativo else None
        precio_bruto = precio_el.get_text(" ", strip=True) if precio_el else None

        # Normalizo el precio una sola vez para guardar tanto la etiqueta limpia como el valor numérico
        resultados.append({
            "titulo": titulo_el.get_text(strip=True) if titulo_el else None,
            "href": href_relativo,
            "url": url_completa,
            "precio_texto": normalizar_precio_texto(precio_bruto),
            "precio": convertir_precio_numerico(precio_bruto),
        })

    return resultados


def obtener_siguiente_url(html: str, url_actual: str) -> str | None:
    sopa = BeautifulSoup(html, "html.parser")
    enlace_siguiente = sopa.select_one("li.next a")

    # Devuelvo None cuando ya no existe enlace next para cerrar la paginación
    if not enlace_siguiente or not enlace_siguiente.has_attr("href"):
        return None

    return urljoin(url_actual, enlace_siguiente["href"])


def recorrer_catalogo(url_inicial: str, max_paginas: int = 100, pausa: float = 0.2) -> list[dict]:
    todos_los_peluches = []
    url_actual: str | None = url_inicial
    paginas_recorridas = 0

    while url_actual and paginas_recorridas < max_paginas:
        html = obtener_html(url_actual)
        todos_los_peluches.extend(extraer_peluche_con_precio(html, url_actual))
        paginas_recorridas += 1

        url_actual = obtener_siguiente_url(html, url_actual)
        if url_actual and pausa > 0:
            # Aplico una breve pausa para no saturar el servidor entre páginas
            time.sleep(pausa)

    return todos_los_peluches


def guardar_json(datos: list[dict], ruta_archivo: str) -> None:
    with open(ruta_archivo, "w", encoding="utf-8") as archivo:
        json.dump(datos, archivo, ensure_ascii=False, indent=2)


def guardar_postgres(datos: list[dict], dsn: str) -> None:
    if not datos:
        return

    sql_crear_tabla = """
    CREATE TABLE IF NOT EXISTS peluches_disney (
        id SERIAL PRIMARY KEY,
        titulo TEXT,
        href TEXT,
        url TEXT UNIQUE,
        precio_texto TEXT,
        precio NUMERIC(10, 2),
        actualizado_en TIMESTAMPTZ DEFAULT NOW()
    );
    """

    sql_upsert = """
    INSERT INTO peluches_disney (titulo, href, url, precio_texto, precio, actualizado_en)
    VALUES (%(titulo)s, %(href)s, %(url)s, %(precio_texto)s, %(precio)s, NOW())
    ON CONFLICT (url) DO UPDATE SET
        titulo = EXCLUDED.titulo,
        href = EXCLUDED.href,
        precio_texto = EXCLUDED.precio_texto,
        precio = EXCLUDED.precio,
        actualizado_en = NOW();
    """

    # Abro la conexión y confirmo la transacción al salir del bloque with
    with psycopg.connect(dsn) as conexion:
        with conexion.cursor() as cursor:
            cursor.execute(sql_crear_tabla)
            # Recorro los registros normalizados para insertar o actualizar por URL única
            for registro in datos:
                if not registro.get("url"):
                    continue
                cursor.execute(sql_upsert, registro)

def verificar_tabla(dsn):
    # Consulto la base y el esquema activos para verificar si existe la tabla
    with psycopg.connect(dsn) as conexion:
        with conexion.cursor() as cursor:
            cursor.execute(
                "SELECT current_database(), current_schema(), to_regclass('public.peluches_disney');"
            )
            fila = cursor.fetchone()
            print("Base, esquema y tabla:", fila)

def main() -> None:
    url_objetivo = "https://www.liverpool.com.mx/tienda/peluches/catst24857105"
    datos = recorrer_catalogo(url_objetivo)
    guardar_json(datos, "catalogo_peluches.json")
    print("Datos guardados en JSON.")
    dsn = "postgresql://postgres:R0bb34l3x@localhost:5432/scraping_db"
    guardar_postgres(datos, dsn)
    verificar_tabla(dsn)

if __name__ == "__main__":
    main()