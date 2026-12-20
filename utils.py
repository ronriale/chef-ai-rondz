import io
import os
import json
import random
import requests
from concurrent.futures import ThreadPoolExecutor, as_completed, TimeoutError as FuturesTimeout
from urllib.parse import quote
from dotenv import load_dotenv
import streamlit as st
import google.generativeai as genai
from google import genai as genai_new
from google.genai import types as genai_types
from PIL import Image

# Cargar variables de entorno
load_dotenv()


def get_api_key(nombre):
    try:
        return st.secrets.get(nombre) or os.getenv(nombre)
    except Exception:
        return os.getenv(nombre)


# Configurar API
genai.configure(api_key=get_api_key("GOOGLE_API_KEY"))

# Modelos de imagen de Gemini a probar, en orden.
# Si ninguno funciona, usa listar_modelos_de_imagen() para ver cuáles tiene tu clave.
IMAGE_MODELS = [
    "gemini-2.5-flash-image",
    "gemini-3.1-flash-image",
]

# Cabeceras para que los servicios web no rechacen las peticiones
HEADERS = {"User-Agent": "Mozilla/5.0 (ChefAI)"}

# Tiempo máximo total para generar la imagen (segundos)
IMAGE_TOTAL_TIMEOUT = 50

# Guarda el motivo del último fallo de imagen para mostrarlo en la app
LAST_IMAGE_ERROR = ""


def get_structured_recipe(image, meal_type, avoid=None):
    # Genera una receta estructurada en formato JSON utilizando Gemini.
    # 'avoid' es una lista de nombres de platos que NO se deben repetir.
    model = genai.GenerativeModel('gemini-3.5-flash')

    avoid_text = ""
    if avoid:
        lista = "; ".join(a for a in avoid if a)
        if lista:
            avoid_text = (
                f"5.  **Variedad obligatoria:** Ya se generaron estos platos: {lista}. "
                "NO repitas ninguno de ellos ni crees algo parecido. Elige un TIPO de plato "
                "diferente (por ejemplo: sopa, ensalada, pasta, arroz, wrap, bowl, guiso, "
                "sándwich, tortilla, salteado, etc.) distinto a los anteriores."
            )

    prompt = f"""
    Eres un chef experto en IA. Analiza la imagen de los ingredientes proporcionada.
    Tu tarea es crear una receta creativa y deliciosa que sea específicamente un "{meal_type}". Esta es una restricción estricta y obligatoria. La receta DEBE ser un "{meal_type}".

    Sigue estas instrucciones estrictamente:
    1.  **Identifica Ingredientes:** Primero, lista TODOS los ingredientes que puedas identificar en la imagen.
    2.  **Crea una Receta:** Basándote en una selección de esos ingredientes, crea una receta completa.
    3.  **Instrucciones Detalladas:** Para la sección 'instructions', escribe cada paso de la manera más descriptiva y clara posible, como si se lo estuvieras explicando a un principiante. Incluye detalles sobre temperaturas, texturas, tiempos y consejos de preparación en cada paso.
    4.  **Formato de Salida:** Responde ÚNICAMENTE con un objeto JSON. No incluyas texto antes o después del JSON.
        El JSON debe tener la siguiente estructura exacta:
        {{
          "recipe_name": "Nombre del Plato",
          "description": "Una descripción breve y apetitosa del plato.",
          "prep_time": "X minutes",
          "cook_time": "Y minutes",
          "servings": "Z",
          "category": "Saludable",
          "difficulty": "Fácil",
          "detected_ingredients": [
            {{ "name": "Ingrediente 1 detectado", "quantity": "Descripción de la cantidad vista" }},
            {{ "name": "Ingrediente 2 detectado", "quantity": "Descripción de la cantidad vista" }}
          ],
          "recipe_ingredients": [
            {{ "name": "Ingrediente A para la receta", "quantity": "Cantidad necesaria" }},
            {{ "name": "Ingrediente B para la receta", "quantity": "Cantidad necesaria" }}
          ],
          "instructions": [
            "Paso 1 de la preparación, muy detallado.",
            "Paso 2 de la preparación, muy detallado.",
            "Paso 3 de la preparación, muy detallado."
          ],
          "pro_tips": [
            "Un consejo profesional.",
            "Otro consejo profesional."
          ],
          "nutritional_benefits": [
            "Beneficio nutricional 1.",
            "Beneficio nutricional 2."
          ]
        }}
    {avoid_text}
    """

    response = model.generate_content(
        [prompt, image],
        generation_config=genai.types.GenerationConfig(temperature=1.1),
    )
    print("GEMINI TERMINÓ DE GENERAR LA RECETA")
    try:
        # Limpiar la respuesta para asegurar que sea un JSON válido
        json_text = response.text.strip().replace("```json", "").replace("```", "")
        recipe_data = json.loads(json_text)
        return recipe_data
    except (json.JSONDecodeError, IndexError) as e:
        print(f"Error al decodificar JSON: {e}")
        print(f"Respuesta recibida: {response.text}")
        return None


def _image_from_gemini(recipe_name, description, errores):
    # Intento 1: generar la imagen con Gemini.
    api_key = get_api_key("GOOGLE_API_KEY")
    if not api_key:
        errores.append("No se encontró GOOGLE_API_KEY en tu archivo .env")
        return None

    # timeout en milisegundos: 30 s por modelo
    client = genai_new.Client(
        api_key=api_key,
        http_options=genai_types.HttpOptions(timeout=30000),
    )
    config = genai_types.GenerateContentConfig(
        response_modalities=["TEXT", "IMAGE"]
    )
    prompt = (
        f"Fotografía profesional de comida del plato terminado: {recipe_name}. "
        f"{description} "
        "Servido en un plato bonito, iluminación natural, vista cenital, "
        "fondo de cocina desenfocado, colores apetitosos, alta calidad."
    )

    for model_name in IMAGE_MODELS:
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=[prompt],
                config=config,
            )
            for part in response.candidates[0].content.parts:
                if getattr(part, "inline_data", None):
                    return Image.open(io.BytesIO(part.inline_data.data))
            errores.append(f"{model_name}: respondió sin imagen")
        except Exception as error:
            print(f"Error generando imagen con {model_name}: {error}")
            errores.append(f"{model_name}: {str(error)[:300]}")
    return None


def _image_from_fallback(recipe_name, errores):
    # Intento 2: servicio gratuito de generación (Pollinations), sin clave.
    prompt = (
        f"professional food photography of {recipe_name}, "
        "plated dish, natural light, top view, appetizing, high quality"
    )
    url = (
        "https://image.pollinations.ai/prompt/"
        f"{quote(prompt)}?width=1024&height=640&nologo=true"
        f"&seed={random.randint(1, 999999)}"
    )
    try:
        respuesta = requests.get(url, headers=HEADERS, timeout=40)
        respuesta.raise_for_status()
        return Image.open(io.BytesIO(respuesta.content))
    except Exception as error:
        print(f"Error con el servicio de respaldo: {error}")
        errores.append(f"Respaldo (Pollinations): {str(error)[:300]}")
    return None


def _image_from_tavily(recipe_name, errores):
    # Último recurso: busca una foto del plato en internet con Tavily.
    # No genera la imagen: solo se usa si todo lo demás falló.
    api_key = get_api_key("TAVILY_API_KEY")
    if not api_key:
        return None

    try:
        from tavily import TavilyClient
    except ImportError:
        return None

    try:
        tavily = TavilyClient(api_key=api_key)
        resultado = tavily.search(
            query=f"Foto de un plato de {recipe_name}",
            search_depth="basic",
            include_images=True,
            max_results=1,
        )
        for item in resultado.get("images", [])[:3]:
            link = item if isinstance(item, str) else item.get("url")
            if not link:
                continue
            try:
                respuesta = requests.get(link, headers=HEADERS, timeout=15)
                respuesta.raise_for_status()
                return Image.open(io.BytesIO(respuesta.content))
            except Exception:
                continue
        errores.append("Tavily: no devolvió imágenes descargables")
    except Exception as error:
        print(f"Error con Tavily: {error}")
        errores.append(f"Tavily: {str(error)[:300]}")
    return None


def get_recipe_image(recipe_name, description=""):
    # Obtiene una imagen del plato.
    # Gemini y el servicio gratuito corren a la vez; gana el primero que responda.
    # Si ambos fallan, intenta Tavily como último recurso.
    # Devuelve una imagen PIL, o None. Si falla, el motivo queda en LAST_IMAGE_ERROR.
    global LAST_IMAGE_ERROR
    LAST_IMAGE_ERROR = ""
    errores = []
    imagen = None

    pool = ThreadPoolExecutor(max_workers=2)
    futuros = [
        pool.submit(_image_from_gemini, recipe_name, description, errores),
        pool.submit(_image_from_fallback, recipe_name, errores),
    ]

    try:
        for futuro in as_completed(futuros, timeout=IMAGE_TOTAL_TIMEOUT):
            try:
                resultado = futuro.result()
            except Exception as error:
                errores.append(f"Error inesperado: {str(error)[:200]}")
                continue
            if resultado:
                imagen = resultado
                break
    except FuturesTimeout:
        errores.append(f"Se agotó el tiempo ({IMAGE_TOTAL_TIMEOUT} s) generando la imagen")
    finally:
        pool.shutdown(wait=False, cancel_futures=True)

    if imagen is None:
        imagen = _image_from_tavily(recipe_name, errores)

    if imagen is None:
        LAST_IMAGE_ERROR = "\n\n".join(errores)
    return imagen


def listar_modelos_de_imagen():
    # Herramienta de diagnóstico: imprime los modelos de imagen de tu clave.
    client = genai_new.Client(api_key=os.getenv("GOOGLE_API_KEY"))
    for m in client.models.list():
        if "image" in m.name.lower():
            print(m.name)