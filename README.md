# Grafit — Devis Accord-Cadre (Streamlit)

App Streamlit minimaliste pour rechercher des lignes d'accord-cadre, ajouter au devis, éditer quantités/prix, et exporter CSV/Excel.

## Lancer en local
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Déploiement Streamlit Cloud
1. Pousse ce repo sur GitHub (public ou privé).
2. Va sur https://share.streamlit.io → **New app**.
3. Sélectionne ton repo, la branche, et mets **Main file path = app.py**.
4. Déploie 🎉

### Ajouter toute ta base
Édite `data.py` et colle l'intégralité des items sous forme Python :
```python
{"ref": "1A", "name": "...", "price": 95.0, "unit": "ml", "category": "Génie Civil"}
```
Garantie: `price` doit être un nombre, pas une chaîne.
