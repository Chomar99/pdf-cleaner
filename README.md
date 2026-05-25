# PDF Cleaner — Bons de livraison First Delivery

Interface web simple pour nettoyer automatiquement les bons de livraison PDF de First Delivery (Efrez.tn).

## Ce que ça fait

Sur chaque page du PDF, le programme :
- **Masque le numéro CIN `11118797`** (remplacé par blanc)
- **Supprime le contrat arabe** (عـقـد / تـوكيل et tout le texte en dessous)

## Structure du projet

```
pdf-cleaner/
├── app.py              # Serveur Flask
├── requirements.txt    # Dépendances Python
├── templates/
│   └── index.html      # Interface web
└── README.md
```

## Installation locale

### 1. Cloner le projet

```bash
git clone https://github.com/ton-compte/pdf-cleaner.git
cd pdf-cleaner
```

### 2. Créer un environnement virtuel

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Mac / Linux
source venv/bin/activate
```

### 3. Installer les dépendances

```bash
pip install -r requirements.txt
```

### 4. Lancer l'application

```bash
python app.py
```

Ouvrir http://localhost:5000 dans le navigateur.

---

## Déploiement sur Railway / Render / Heroku

### Railway (recommandé — gratuit)

1. Créer un compte sur [railway.app](https://railway.app)
2. Nouveau projet → Deploy from GitHub
3. Sélectionner ce repository
4. Railway détecte Flask automatiquement ✓

### Render

1. Créer un compte sur [render.com](https://render.com)
2. New Web Service → connecter GitHub
3. Build command : `pip install -r requirements.txt`
4. Start command : `gunicorn app:app`

### Variable d'environnement (optionnel)

```
PORT=5000
```

---

## Personnalisation

Pour adapter à d'autres textes à masquer, modifier dans `app.py` la fonction `clean_pdf()` :

```python
# Ajouter d'autres numéros à masquer
hits = page.search_for("VOTRE_TEXTE_ICI")

# Ou modifier le texte arabe de départ
arabic_hits = page.search_for("AUTRE_TEXTE_ARABE")
```

## Technologies

- **Python 3.10+**
- **Flask** — serveur web
- **PyMuPDF (fitz)** — traitement PDF
- **HTML/CSS/JS** — interface front-end (aucun framework requis)

## Licence

MIT
