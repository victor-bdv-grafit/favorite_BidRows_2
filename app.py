import streamlit as st
import pandas as pd
from io import BytesIO
from data import ACCORD_CADRE_DATA, FAVORITES

st.set_page_config(page_title="Grafit - Devis Accord-Cadre", layout="wide")

# --- State ---
if "cart" not in st.session_state:
    # cart: {ref, name, unit, qty, price, total}
    st.session_state.cart = []

DATA = pd.DataFrame(ACCORD_CADRE_DATA)

# --- Helpers ---
def add_to_cart(item, qty=1.0):
    # Si l'article existe déjà -> incrémente
    for row in st.session_state.cart:
        if row["ref"] == item["ref"]:
            row["qty"] += qty
            row["total"] = row["qty"] * row["price"]
            return
    st.session_state.cart.append({
        "ref": item["ref"],
        "name": item["name"],
        "unit": item["unit"],
        "qty": float(qty),
        "price": float(item["price"]),
        "total": float(qty) * float(item["price"]),
    })

def export_excel(df: pd.DataFrame) -> bytes:
    with BytesIO() as buffer:
        with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
            df.to_excel(writer, index=False, sheet_name="Devis")
        return buffer.getvalue()

# --- UI ---
st.title("Grafit — Devis Accord-Cadre")
st.caption("Recherche, favoris, ajout au devis, totaux & export (simplifié).")

c1, c2, c3 = st.columns([2,1,1])

with c1:
    q = st.text_input("🔎 Rechercher (réf, nom, catégorie)…", placeholder="ex: 208B, tranchée, Câbles, Éclairage…").strip()

with c2:
    category = st.selectbox(
        "Catégorie",
        options=["(Toutes)"] + sorted(DATA["category"].unique().tolist()),
        index=0
    )

with c3:
    show_only_priced = st.checkbox("Masquer lignes prix = 0", value=True)

# Filtrage
filtered = DATA.copy()
if q:
    qlow = q.lower()
    filtered = filtered[
        filtered["ref"].str.lower().str.contains(qlow)
        | filtered["name"].str.lower().str.contains(qlow)
        | filtered["category"].str.lower().str.contains(qlow)
    ]
if category != "(Toutes)":
    filtered = filtered[filtered["category"] == category]
if show_only_priced:
    filtered = filtered[filtered["price"] > 0]

# --- Favoris ---
st.subheader("⭐ Favoris")
fav_cols = st.columns(5)
fav_items = DATA[DATA["ref"].isin(FAVORITES)].to_dict(orient="records")
for i, it in enumerate(fav_items):
    with fav_cols[i % 5]:
        if st.button(f"{it['ref']} · {it['name'][:24]}…", key=f"fav_{it['ref']}"):
            add_to_cart(it, qty=1)

# --- Résultats ---
st.subheader("Résultats")
st.caption(f"{len(filtered)} ligne(s)")

def render_row(row):
    cA, cB, cC, cD = st.columns([2.2, 4, 1.4, 1.2])
    with cA:
        st.write(f"**{row['ref']}** — _{row['category']}_")
    with cB:
        st.write(row["name"])
    with cC:
        qty = st.number_input(f"Qté ({row['unit']})", min_value=0.0, value=1.0, step=1.0, key=f"qty_{row['ref']}")
    with cD:
        st.write(f"**{row['price']:.2f} €**")
        if st.button("Ajouter", key=f"add_{row['ref']}"):
            add_to_cart(row, qty)

for _, r in filtered.iterrows():
    render_row(r)

st.divider()

# --- Panier / Devis ---
st.header("🧾 Devis (panier)")
if len(st.session_state.cart) == 0:
    st.info("Le devis est vide. Ajoute des lignes via la recherche ou les favoris.")
else:
    cart_df = pd.DataFrame(st.session_state.cart)
    # Édition inline des quantités
    edited = st.data_editor(
        cart_df,
        num_rows="fixed",
        column_config={
            "ref": "Réf.",
            "name": "Libellé",
            "unit": "Unité",
            "qty": st.column_config.NumberColumn("Quantité"),
            "price": st.column_config.NumberColumn("PVU (€)"),
            "total": st.column_config.NumberColumn("Total (€)"),
        },
        hide_index=True,
        key="cart_editor"
    )

    # Recalcule les totaux si quantités/prix modifiés
    edited["total"] = (edited["qty"].astype(float) * edited["price"].astype(float)).round(2)
    st.session_state.cart = edited.to_dict(orient="records")

    total_general = edited["total"].sum()
    st.metric("Total général", f"{total_general:,.2f} €".replace(",", " ").replace(".", ","))

    col_exp1, col_exp2, col_cls = st.columns([1,1,1])
    with col_exp1:
        csv = edited.to_csv(index=False).encode("utf-8")
        st.download_button("⬇️ Export CSV", data=csv, file_name="devis_grafit.csv", mime="text/csv")
    with col_exp2:
        xls_bytes = export_excel(edited)
        st.download_button("⬇️ Export Excel", data=xls_bytes, file_name="devis_grafit.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    with col_cls:
        if st.button("🗑️ Vider le devis"):
            st.session_state.cart = []
            st.rerun()

st.caption("Version Streamlit Cloud — animations/onglets/DnD simplifiés.")