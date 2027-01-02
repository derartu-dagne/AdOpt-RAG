
import os
import html
import uuid
import requests
import streamlit as st

from app.core.config import get_settings


# =========================================================
# CONFIGURATION
# =========================================================

cfg = get_settings()

API_BASE_URL = os.getenv(
    "API_BASE_URL",
    cfg.api_base_url
).rstrip("/")

API_ENDPOINT = f"{API_BASE_URL}/api/v1/recommend"

TOP_K = 8


# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="E-Commerce Assistant",
    page_icon="🛍️",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# =========================================================
# SESSION STATE
# =========================================================

if "products" not in st.session_state:
    st.session_state.products = []

if "searched" not in st.session_state:
    st.session_state.searched = False

if "search_query" not in st.session_state:
    st.session_state.search_query = ""

if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())


# =========================================================
# CUSTOM CSS
# =========================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@600;700&display=swap');

:root {
    --green: #245c43;
    --green-dark: #194630;
    --background: #f6f8f5;
    --text: #26372d;
    --muted: #89958c;
    --border: #e7ece7;
}

.stApp {
    background: var(--background);
    color: var(--text);
    font-family: 'DM Sans', sans-serif;
}

.main .block-container {
    max-width: 1250px;
    padding: 0.8rem 1.8rem 1.2rem;
}

#MainMenu,
footer,
section[data-testid="stSidebar"] {
    display: none !important;
}

header[data-testid="stHeader"] {
    background: transparent;
}

/* HEADER */

.navbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 4px 0 10px;
    border-bottom: 1px solid var(--border);
    margin-bottom: 13px;
}

.brand {
    font-family: 'Playfair Display', serif;
    font-size: 23px;
    font-weight: 700;
    color: var(--green);
}

.brand span {
    color: #b28b51;
}

.nav-label {
    font-size: 9px;
    font-weight: 700;
    letter-spacing: 1.3px;
    color: var(--muted);
}

/* SINGLE SEARCH BOX */

div[data-testid="stForm"] {
    max-width: 740px;
    margin: 0 auto 10px;
    padding: 5px !important;
    background: #ffffff !important;
    border: 1px solid #dce5dd !important;
    border-radius: 9px !important;
    box-shadow: 0 3px 12px rgba(34, 72, 48, 0.05);
}

div[data-testid="stForm"] [data-testid="stHorizontalBlock"] {
    align-items: center;
    gap: 4px;
}

div[data-testid="stForm"] div[data-testid="stTextInput"],
div[data-testid="stForm"] div[data-testid="stTextInput"] > div,
div[data-testid="stForm"] div[data-baseweb="input"],
div[data-testid="stForm"] div[data-baseweb="base-input"] {
    background: #ffffff !important;
    border: none !important;
    box-shadow: none !important;
}

div[data-testid="stForm"] div[data-testid="stTextInput"] {
    margin: 0 !important;
}

div[data-testid="stForm"] input {
    height: 36px !important;
    min-height: 36px !important;
    background: #ffffff !important;
    color: #111111 !important;
    -webkit-text-fill-color: #111111 !important;
    caret-color: #111111 !important;
    border: none !important;
    border-radius: 6px !important;
    font-size: 12px !important;
    padding: 0 10px !important;
    box-shadow: none !important;
}

div[data-testid="stForm"] input::placeholder {
    color: #777777 !important;
    -webkit-text-fill-color: #777777 !important;
    opacity: 1 !important;
}

div[data-testid="stForm"] input:focus {
    background: #ffffff !important;
    color: #111111 !important;
    -webkit-text-fill-color: #111111 !important;
    border: none !important;
    box-shadow: none !important;
    outline: none !important;
}

div[data-testid="stFormSubmitButton"] button {
    height: 36px;
    min-height: 36px;
    border: none;
    border-radius: 7px;
    background: var(--green);
    color: #ffffff !important;
    font-size: 11px;
    font-weight: 700;
    padding: 0 13px;
}

div[data-testid="stFormSubmitButton"] button:hover {
    background: var(--green-dark);
    color: #ffffff !important;
}

/* RESULTS HEADING */

.results-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin: 9px 0 9px;
}

.results-title {
    font-family: 'Playfair Display', serif;
    font-size: 18px;
    font-weight: 700;
    color: var(--text);
}

.results-count {
    font-size: 9px;
    color: var(--green);
    background: #eaf3ed;
    padding: 4px 9px;
    border-radius: 15px;
    font-weight: 600;
}

/* COMPACT PRODUCT CARDS */

[data-testid="stVerticalBlockBorderWrapper"] {
    background: #ffffff;
    border: 1px solid var(--border) !important;
    border-radius: 9px !important;
    padding: 5px !important;
    margin-bottom: 5px;
    box-shadow: 0 2px 8px rgba(30, 60, 40, 0.035);
    transition: all 0.2s ease;
}

[data-testid="stVerticalBlockBorderWrapper"]:hover {
    border-color: #c9d9cc !important;
    box-shadow: 0 5px 13px rgba(30, 60, 40, 0.08);
    transform: translateY(-2px);
}

/* PRODUCT IMAGES */

[data-testid="stImage"] {
    margin-bottom: 3px;
}

[data-testid="stImage"] img {
    width: 100%;
    height: 62px;
    object-fit: contain;
    background: #f8faf8;
    border-radius: 6px;
    padding: 3px;
}

/* PRODUCT DETAILS */

.product-title {
    font-size: 9px;
    line-height: 1.3;
    font-weight: 700;
    color: #293b30;
    min-height: 24px;
    margin: 2px 0;
}

.product-brand {
    font-size: 8px;
    color: #89958c;
    margin-bottom: 4px;
}

.product-bottom {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 2px;
    border-top: 1px solid #f0f3f0;
    padding-top: 4px;
}

.product-price {
    font-size: 10px;
    font-weight: 800;
    color: var(--green);
}

.product-rating {
    font-size: 8px;
    font-weight: 600;
    color: #a47b36;
    background: #fbf6e9;
    padding: 2px 4px;
    border-radius: 4px;
    white-space: nowrap;
}

.rating-unavailable {
    font-size: 8px;
    color: var(--muted);
}

/* EMPTY STATE */

.empty-state {
    text-align: center;
    background: white;
    border: 1px dashed #dce5dd;
    border-radius: 10px;
    padding: 20px;
    color: var(--muted);
    font-size: 12px;
}

/* FOOTER */

.site-footer {
    border-top: 1px solid var(--border);
    margin-top: 20px;
    padding-top: 10px;
    text-align: center;
    color: #9aa59c;
    font-size: 9px;
}

/* RESPONSIVE */

@media(max-width: 768px) {
    .main .block-container {
        padding: 0.6rem 0.8rem;
    }

    .brand {
        font-size: 19px;
    }

    .nav-label {
        font-size: 7px;
    }

    [data-testid="stImage"] img {
        height: 55px;
    }

    .product-title {
        font-size: 8px;
    }
}
</style>
""", unsafe_allow_html=True)


# =========================================================
# HELPER FUNCTIONS
# =========================================================

def safe_float(value):
    try:
        result = float(value)
        return result if result == result else None
    except (ValueError, TypeError):
        return None


def display_price(product):
    price = safe_float(product.get("price"))

    if price is not None and price > 0:
        return f"${price:,.2f}"

    return "Price unavailable"


def safe_image(url):
    return (
        isinstance(url, str)
        and url.startswith(("https://", "http://"))
    )


def short_text(value, limit=55):
    value = " ".join(str(value or "").split())

    if len(value) > limit:
        return value[:limit].rsplit(" ", 1)[0] + "..."

    return value


# =========================================================
# API REQUEST
# =========================================================

def fetch_recommendations(query):

    response = requests.post(
        API_ENDPOINT,
        json={
            "session_id": st.session_state.session_id,
            "query": query,
            "top_k": TOP_K
        },
        timeout=300
    )

    response.raise_for_status()

    data = response.json()

    st.session_state.products = (
        data.get("products") or []
    )[:TOP_K]

    st.session_state.searched = True
    st.session_state.search_query = query


# =========================================================
# HEADER
# =========================================================

st.markdown("""
<div class="navbar">
    <div class="brand">E-Commerce <span>Assistant.</span></div>
    <div class="nav-label">INTELLIGENT PRODUCT DISCOVERY</div>
</div>
""", unsafe_allow_html=True)


# =========================================================
# SEARCH BAR
# =========================================================

left, center, right = st.columns([1, 6, 1])

with center:

    with st.form("product_search", clear_on_submit=False):

        search_col, button_col = st.columns(
            [6, 1],
            gap="small"
        )

        with search_col:

            query = st.text_input(
                "Product search",
                placeholder="Search products...",
                label_visibility="collapsed",
                value=st.session_state.search_query
            )

        with button_col:

            search_clicked = st.form_submit_button(
                "Search",
                use_container_width=True
            )


# =========================================================
# SEARCH PROCESSING
# =========================================================

if search_clicked:

    if query.strip():

        try:

            with st.spinner("Searching..."):
                fetch_recommendations(query.strip())

        except requests.RequestException as exc:

            st.error("Unable to connect to the recommendation API.")
            st.caption(str(exc))

    else:

        st.warning("Enter a product to search.")


# =========================================================
# PRODUCT RECOMMENDATIONS
# =========================================================

if st.session_state.searched:

    products = st.session_state.products

    st.markdown(
        f"""
        <div class="results-header">
            <div class="results-title">Recommended products</div>
            <div class="results-count">{len(products)} products</div>
        </div>
        """,
        unsafe_allow_html=True
    )

    if products:

        columns = st.columns(4, gap="small")

        for index, product in enumerate(products[:TOP_K]):

            with columns[index % 4]:

                with st.container(border=True):

                    image_url = product.get("image_url")

                    if safe_image(image_url):

                        st.image(
                            image_url,
                            use_container_width=True
                        )

                    else:

                        st.markdown(
                            """
                            <div style="
                                height:62px;
                                background:#f8faf8;
                                border-radius:6px;
                                display:flex;
                                align-items:center;
                                justify-content:center;
                                color:#b0bcb2;
                                font-size:20px;">
                                ◇
                            </div>
                            """,
                            unsafe_allow_html=True
                        )

                    title = html.escape(
                        short_text(
                            product.get("title"),
                            55
                        ) or "Unnamed product"
                    )

                    brand = html.escape(
                        short_text(
                            product.get("brand"),
                            20
                        ) or "Unknown brand"
                    )

                    price = html.escape(
                        display_price(product)
                    )

                    rating = safe_float(
                        product.get("rating")
                    )

                    rating_html = (
                        f'<div class="product-rating">★ {rating:.1f}</div>'
                        if rating is not None
                        else '<div class="rating-unavailable">No rating</div>'
                    )

                    st.markdown(
                        f"""
                        <div class="product-title">{title}</div>
                        <div class="product-brand">{brand}</div>
                        <div class="product-bottom">
                            <div class="product-price">{price}</div>
                            {rating_html}
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

    else:

        st.markdown(
            """
            <div class="empty-state">
                No matching products found. Try another search.
            </div>
            """,
            unsafe_allow_html=True
        )


# =========================================================
# FOOTER
# =========================================================

st.markdown("""
<div class="site-footer">
    E-Commerce Assistant · Intelligent Product Discovery
</div>
""", unsafe_allow_html=True)
