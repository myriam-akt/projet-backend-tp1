import os
import math
from functools import wraps
from flask import Flask, render_template, redirect, url_for, request, session, flash, abort
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "ma_cle_secrete")
DEBUG = os.getenv("FLASK_DEBUG", "0") == "1"
PORT = int(os.getenv("FLASK_PORT", 8000))

# Données de test
BOOKS = [{"id": i, "title": f"Livre {i}", "author": "Hugo", "desc": "Roman..."} for i in range(1, 15)]
NEXT_ID = 15
ADMIN_USER = {"username": "admin", "password": "admin"}

# Sécurité : Vérifie si connecté
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "username" not in session:
            flash("Connectez-vous d'abord.", "error")
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# --- AUTHENTIFICATION ---

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = request.form.get("username")
        pwd = request.form.get("password")
        if user == ADMIN_USER["username"] and pwd == ADMIN_USER["password"]:
            session["username"] = user
            return redirect(url_for('home'))
        flash("Erreur identifiants.", "error")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for('login'))

# --- GESTION DES LIVRES ---

@app.route("/")
@login_required
def home():
    # Récupération paramètres
    search = request.args.get("search", "").lower()
    author = request.args.get("author", "")
    page = request.args.get("page", 1, type=int)
    PER_PAGE = 5

    # Filtrage
    books_list = BOOKS
    if search:
        books_list = [b for b in books_list if search in b["title"].lower()]
    if author:
        books_list = [b for b in books_list if author == b["author"]]

    # Pagination
    total_pages = math.ceil(len(books_list) / PER_PAGE)
    start = (page - 1) * PER_PAGE
    current_books = books_list[start : start + PER_PAGE]
    
    # Liste des auteurs pour le menu déroulant
    authors = sorted(list(set(b["author"] for b in BOOKS)))

    return render_template("index.html", books=current_books, page=page, total_pages=total_pages, search=search, author_filter=author, authors=authors)

@app.route("/book/<int:id>")
@login_required
def book_detail(id):
    book = next((b for b in BOOKS if b["id"] == id), None)
    return render_template("book_detail.html", book=book) if book else "Livre introuvable", 404

@app.route("/book/new", methods=["GET", "POST"])
@login_required
def create_book():
    global NEXT_ID
    if request.method == "POST":
        title = request.form.get("title")
        author = request.form.get("author")
        desc = request.form.get("desc")
        
        if title and author:
            BOOKS.append({"id": NEXT_ID, "title": title, "author": author, "desc": desc})
            NEXT_ID += 1
            flash("Livre ajouté.", "success")
            return redirect(url_for('home'))
        flash("Titre et auteur obligatoires.", "error")
    return render_template("book_form.html", action="Ajouter", book={})

@app.route("/book/<int:id>/edit", methods=["GET", "POST"])
@login_required
def edit_book(id):
    book = next((b for b in BOOKS if b["id"] == id), None)
    if not book: return "Livre introuvable", 404

    if request.method == "POST":
        book["title"] = request.form.get("title")
        book["author"] = request.form.get("author")
        book["desc"] = request.form.get("desc")
        flash("Livre modifié.", "success")
        return redirect(url_for('book_detail', id=id))

    return render_template("book_form.html", action="Modifier", book=book)

@app.route("/book/<int:id>/delete", methods=["GET", "POST"])
@login_required
def delete_book(id):
    book = next((b for b in BOOKS if b["id"] == id), None)
    if not book: return "Introuvable", 404

    if request.method == "POST":
        BOOKS.remove(book)
        flash("Livre supprimé.", "success")
        return redirect(url_for('home'))
    
    return render_template("delete_confirm.html", book=book)

if __name__ == "__main__":
    app.run(debug=DEBUG, host="127.0.0.1", port=PORT)