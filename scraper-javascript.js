import { writeFile } from "node:fs/promises";
import * as cheerio from "cheerio";

async function obtenerHtml(url) {
  // Configuro un tiempo de espera para evitar que una petición cuelgue el proceso
  const respuesta = await fetch(url, {
    headers: { "User-Agent": "Mozilla/5.0" },
    signal: AbortSignal.timeout(15000),
  });

  if (!respuesta.ok) {
    throw new Error(`Error HTTP ${respuesta.status} al solicitar ${url}`);
  }

  return respuesta.text();
}

function extraerDatos(html) {
  const $ = cheerio.load(html);
  const resultados = [];

  $("article.item").each((_, elemento) => {
    const titulo = $(elemento).find("h2").text().trim() || null;
    const url = $(elemento).find("a").attr("href") || null;
    resultados.push({ titulo, url });
  });

  return resultados;
}

async function guardarJson(datos, rutaArchivo) {
  await writeFile(rutaArchivo, JSON.stringify(datos, null, 2), "utf8");
}

async function main() {
  const urlObjetivo = "https://ejemplo.com/catalogo";
  const html = await obtenerHtml(urlObjetivo);
  const datos = extraerDatos(html);
  await guardarJson(datos, "salida_js.json");
}

main().catch((error) => {
  console.error("Fallo durante el scraping:", error);
});