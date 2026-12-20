import streamlit as st
from PIL import Image
import utils

st.set_page_config(
    page_title="Chef AI",
    page_icon="🍌",
    layout="wide"
)


def apply_theme(dark):
    if dark:
        background = "#202124"
        foreground = "#f5f5f5"
        card = "#30343b"
        border = "#50545c"
        upload = "#30343b"
    else:
        background = "#ffffff"
        foreground = "#252525"
        card = "#fafafa"
        border = "#e5e5e5"
        upload = "#fff8f2"

    st.markdown(f"""
    <style>
    .stApp {{
        background-color: {background} !important;
        color: {foreground} !important;
    }}

    .block-container {{
        max-width: 1200px;
        padding-top: 2rem;
    }}

    .stApp h1, .stApp h2, .stApp h3,
    .stApp p, .stApp label,
    .stApp [data-testid="stMarkdownContainer"] {{
        color: {foreground};
    }}

    .brand {{
        text-align: center;
        color: #d95b16 !important;
        font-size: 36px;
        font-weight: 800;
        padding: 35px 15px 20px;
        line-height: 1.4;
        width: 100%;
        box-sizing: border-box;
        border-bottom: 1px solid {border};
        margin-bottom: 25px;
    }}

    .intro {{
        text-align: center;
        margin: 25px 0;
    }}

    .intro h1 {{
        font-size: 30px;
        color: {foreground} !important;
    }}

    .intro p {{
        color: {foreground} !important;
        font-size: 16px;
    }}

    [data-testid="stFileUploader"] {{
        background-color: {upload} !important;
        border: 2px dashed #e85b0b !important;
        border-radius: 12px;
        padding: 15px;
    }}

    [data-testid="stFileUploader"] section {{
        background-color: {upload} !important;
    }}

    [data-testid="stFileUploader"] span,
    [data-testid="stFileUploader"] small,
    [data-testid="stFileUploader"] p,
    [data-testid="stFileUploader"] label {{
        color: {foreground} !important;
    }}

    [data-testid="stFileUploader"] button {{
        background-color: #e85b0b !important;
        color: white !important;
        border: none !important;
        border-radius: 8px;
    }}

    div.stButton > button {{
        border-radius: 10px;
        min-height: 48px;
        font-weight: 700;
    }}

    div.stButton > button[kind="primary"] {{
        background-color: #e85b0b;
        border: none;
        color: white;
    }}

    div.stButton > button[kind="primary"] p {{
        color: white !important;
    }}

    /* BOTONES SECUNDARIOS (Prueba otra receta / Imprimir receta) */
    div.stButton > button[kind="secondary"] {{
        background-color: {card} !important;
        border: 1px solid {border} !important;
        color: {foreground} !important;
    }}

    div.stButton > button[kind="secondary"] p,
    div.stButton > button[kind="secondary"] span,
    div.stButton > button[kind="secondary"] div {{
        color: {foreground} !important;
    }}

    div.stButton > button[kind="secondary"]:hover {{
        border-color: #e85b0b !important;
        color: #e85b0b !important;
    }}

    div.stButton > button[kind="secondary"]:hover p {{
        color: #e85b0b !important;
    }}

    .detected {{
        background: {card};
        border-radius: 12px;
        padding: 15px;
        margin: 15px 0;
    }}

    .detected-item {{
        background: {card};
        border: 1px solid {border};
        border-radius: 8px;
        padding: 10px;
        margin: 4px 0;
        color: {foreground};
    }}

    .detected-used {{
        background: #eaf9f0;
        border: 1px solid #b9e8ca;
        border-radius: 8px;
        padding: 10px;
        margin: 4px 0;
        color: #252525;
    }}

    .step-card {{
        border: 1px solid {border};
        border-radius: 10px;
        padding: 15px;
        margin: 10px 0;
        background: {card};
        color: {foreground};
    }}

    .tip-box {{
        background: {card};
        border-radius: 12px;
        padding: 16px;
        margin: 15px 0;
    }}

    .benefit-box {{
        background: {card};
        border-radius: 12px;
        padding: 16px;
        margin: 15px 0;
    }}

    /* MÉTRICAS (preparación, cocción, porciones, categoría, dificultad) */
    div[data-testid="stMetric"] {{
        background: {card};
        padding: 12px;
        border-radius: 10px;
    }}

    div[data-testid="stMetric"] label,
    div[data-testid="stMetric"] label *,
    div[data-testid="stMetricLabel"],
    div[data-testid="stMetricLabel"] * {{
        color: {foreground} !important;
    }}

    div[data-testid="stMetricValue"],
    div[data-testid="stMetricValue"] * {{
        color: {foreground} !important;
        font-weight: 700;
        font-size: 1.3rem !important;
        white-space: normal !important;
        overflow: visible !important;
        text-overflow: clip !important;
    }}

    /* INTERRUPTOR MODO OSCURO */

    /* Pista del interruptor: ROJO cuando está desactivado */
    .st-key-dark_mode [data-baseweb="checkbox"] > div:first-child {{
        background-color: #e53935 !important;
        border-color: #e53935 !important;
        transform: scale(1.3);
    }}

    /* Pista del interruptor: NARANJA cuando está activado */
    .st-key-dark_mode [data-baseweb="checkbox"]:has(input:checked) > div:first-child {{
        background-color: #ff8c00 !important;
        border-color: #ff8c00 !important;
    }}

    /* Círculo interior blanco */
    .st-key-dark_mode [data-baseweb="checkbox"] > div:first-child > div {{
        background-color: #ffffff !important;
    }}

    /* Texto "Modo oscuro": normal, sin fondo */
    .st-key-dark_mode [data-baseweb="checkbox"] > div:last-child,
    .st-key-dark_mode [data-testid="stWidgetLabel"],
    .st-key-dark_mode label p {{
        background: transparent !important;
        color: {foreground} !important;
    }}

    </style>
    """, unsafe_allow_html=True)


def show_header():
    st.markdown(
        "<div style='height: 35px;'></div>",
        unsafe_allow_html=True
    )

    col1, col2 = st.columns([5, 2])

    with col1:
        st.markdown(
            '<div class="creator">✨ Creado por <b>Rondz</b></div>',
            unsafe_allow_html=True
        )

    with col2:
        dark = st.toggle(
            "🌙 Modo oscuro",
            key="dark_mode"
        )

    st.markdown(
        """
        <div class="brand">
            🍌 Chef AI
        </div>
        """,
        unsafe_allow_html=True
    )

    return dark


def show_recipe_image(data, slot):
    """Genera (una sola vez) y muestra la imagen del plato en el hueco 'slot'."""
    recipe_name = data.get("recipe_name", "receta")
    img_key = f"img_{recipe_name}"

    with slot.container():
        # Se guarda en session_state para que no se regenere cada vez
        # que marcas un ingrediente (Streamlit recarga la página en cada clic)
        if img_key not in st.session_state:
            with st.spinner("🎨 Generando la imagen de tu plato..."):
                generated = utils.get_recipe_image(
                    recipe_name,
                    data.get("description", "")
                )
            if generated:
                st.session_state[img_key] = generated

        if img_key in st.session_state:
            st.image(st.session_state[img_key], use_container_width=True)
        else:
            st.info("No se pudo generar la imagen de este plato.")
            if utils.LAST_IMAGE_ERROR:
                st.error(utils.LAST_IMAGE_ERROR)
            if st.button("🔄 Reintentar imagen"):
                st.rerun()


def show_recipe(data):
    st.markdown("---")

    # Hueco para la imagen: la receta se muestra primero y la imagen se llena al final
    image_slot = st.empty()

    st.title(data.get("recipe_name", "Tu receta"))
    st.write(data.get("description", ""))

    cols = st.columns(5)

    labels = [
        ("⏱️ Preparación", data.get("prep_time", "—")),
        ("🍳 Cocción", data.get("cook_time", "—")),
        ("👥 Porciones", data.get("servings", "—")),
        ("🥗 Categoría", data.get("category", "—")),
        ("⭐ Dificultad", data.get("difficulty", "—")),
    ]

    for col, (label, value) in zip(cols, labels):
        with col:
            st.metric(label, str(value))

    detected = data.get("detected_ingredients", [])

    used_names = {
        str(item.get("name", "")).strip().lower()
        for item in data.get("recipe_ingredients", [])
    }

    st.subheader("📸 Ingredientes detectados")
    st.info("🟢 Los ingredientes en verde se utilizaron en la receta.")

    if detected:
        cols = st.columns(3)

        for index, item in enumerate(detected):
            name = item.get("name", "Ingrediente")
            quantity = item.get("quantity", "")

            is_used = name.strip().lower() in used_names
            css_class = "detected-used" if is_used else "detected-item"

            with cols[index % 3]:
                st.markdown(
                    f'<div class="{css_class}">'
                    f'<b>{name}</b><br><small>{quantity}</small></div>',
                    unsafe_allow_html=True
                )
    else:
        st.write("No se recibió una lista de ingredientes detectados.")

    st.subheader("🛒 Ingredientes")

    for index, item in enumerate(data.get("recipe_ingredients", [])):
        name = item.get("name", "Ingrediente")
        quantity = item.get("quantity", "")

        st.checkbox(
            f"{quantity} {name}",
            key=f"ingredient_{index}"
        )

    st.subheader("👨‍🍳 Instrucciones")

    for index, step in enumerate(data.get("instructions", []), start=1):
        st.markdown(
            f'<div class="step-card"><b>🟠 {index}</b> &nbsp; {step}</div>',
            unsafe_allow_html=True
        )

    tips = data.get("pro_tips", [])

    if tips:
        st.subheader("💡 Consejos profesionales")
        for tip in tips:
            st.markdown(f"- {tip}")

    benefits = data.get("nutritional_benefits", [])

    if benefits:
        st.subheader("🥗 Beneficios nutricionales")
        for benefit in benefits:
            st.markdown(f"- {benefit}")

    st.markdown("---")

    col1, col2 = st.columns(2)

    with col1:
        if st.button("🔎 Prueba otra receta", use_container_width=True):
            st.session_state.recipe = None
            st.rerun()

    with col2:
        if st.button("🖨️ Imprimir receta", use_container_width=True):
            st.info("Para imprimir, utiliza Ctrl + P en tu teclado.")

    # La imagen se genera al final para no retrasar la receta
    show_recipe_image(data, image_slot)


def main():

    if "dark_mode" not in st.session_state:
        st.session_state.dark_mode = False

    if "recipe" not in st.session_state:
        st.session_state.recipe = None

    if "past_recipes" not in st.session_state:
        st.session_state.past_recipes = []

    apply_theme(st.session_state.dark_mode)

    show_header()

    if st.session_state.recipe:
        show_recipe(st.session_state.recipe)
        return

    st.markdown("""
    <div class="intro">
        <h1>De los ingredientes a un plato delicioso</h1>
        <p>Sube fotos de tus ingredientes y descubre qué puedes preparar.</p>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("📸 Tus ingredientes")

    uploaded_file = st.file_uploader(
        "Muéstrame lo que tienes en casa. Sube una foto de tus ingredientes.",
        type=["jpg", "jpeg", "png", "webp"],
        help="Puedes seleccionar una fotografía de tus ingredientes."
    )

    if uploaded_file:
        try:
            preview = Image.open(uploaded_file)
            st.image(
                preview,
                caption="Vista previa de tus ingredientes",
                use_container_width=True
            )
        except Exception:
            st.error("No se pudo abrir la imagen. Intenta con otra fotografía.")

    st.subheader("🍽️ Estilo de comida")

    food_styles = {
        "🥗 Saludable": "saludable",
        "🍕 Comida rápida": "comida rápida",
        "⚡ Rápida y fácil": "rápida y fácil",
        "🌶️ Picante": "picante",
        "🌱 Vegetariana": "vegetariana",
        "👶 Para niños": "para niños"
    }

    selected_style = st.radio(
        "Selecciona el estilo que prefieres:",
        list(food_styles.keys()),
        horizontal=True,
        label_visibility="collapsed"
    )

    st.write("")

    _, center, _ = st.columns([1, 2, 1])

    with center:
        create = st.button(
            "🔎 Crear mi plato",
            type="primary",
            use_container_width=True
        )

    if create:
        if not uploaded_file:
            st.warning("Por favor, sube una fotografía de tus ingredientes.")
            return

        try:
            # Rebobinar el archivo: ya se leyó para la vista previa
            uploaded_file.seek(0)
            image = Image.open(uploaded_file)

            progress = st.progress(0)
            status = st.empty()

            status.info("👨‍🍳 Analizando tus ingredientes...")
            progress.progress(20)

            recipe_data = utils.get_structured_recipe(
                image,
                food_styles[selected_style],
                avoid=st.session_state.past_recipes[-5:]
            )

            progress.progress(85)
            status.info("✨ Preparando tu receta...")

            if recipe_data:
                st.session_state.past_recipes.append(
                    recipe_data.get("recipe_name", "")
                )

                # Limpiar las casillas de ingredientes de la receta anterior
                for key in list(st.session_state.keys()):
                    if key.startswith("ingredient_"):
                        del st.session_state[key]

                st.session_state.recipe = recipe_data
                progress.progress(100)
                status.success("¡Tu receta está lista!")
                st.rerun()
            else:
                status.error(
                    "No se pudo generar la receta. Inténtalo de nuevo."
                )

        except Exception as error:
            st.error(f"Ocurrió un error: {error}")


if __name__ == "__main__":
    main()