#!/usr/bin/env python3
"""Construit les versions défectueuses de l'application à partir de app/.

- app-buggy/        : les 3 défauts injectés ensemble (version « défectueuse »)
- build/bug1..bug3  : un seul défaut par version (pour attribuer chaque détection)

Usage : python3 bugs/make_buggy.py
"""
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# (identifiant, description, exigence violée, texte original, texte défectueux)
BUGS = [
    ("bug1", "Prix négatifs acceptés", "EF-10",
     "if (priceText === '' || isNaN(price) || price <= 0) {",
     "if (priceText === '' || isNaN(price) || price === 0) {"),
    ("bug2", "Filtrage de recherche incorrect (sensible à la casse)", "EF-11",
     "return products.filter((p) => p.name.toLowerCase().includes(q));",
     "return products.filter((p) => p.name.includes(query.trim()));"),
    ("bug3", "Connexion acceptée avec un mauvais mot de passe", "EF-03",
     "return username === USER.username && password === USER.password;",
     "return username === USER.username && password.length > 0;"),
]


def build(target, bugs):
    if target.exists():
        shutil.rmtree(target)
    shutil.copytree(ROOT / "app", target)
    js = target / "app.js"
    code = js.read_text()
    for bug_id, _, _, original, buggy in bugs:
        assert code.count(original) == 1, f"{bug_id} : texte original introuvable"
        code = code.replace(original, f"{buggy} // DÉFAUT INJECTÉ ({bug_id})")
    js.write_text(code)


def main():
    build(ROOT / "app-buggy", BUGS)
    for bug in BUGS:
        build(ROOT / "build" / bug[0], [bug])
    print("Versions construites : app-buggy/, " + ", ".join(f"build/{b[0]}/" for b in BUGS))


if __name__ == "__main__":
    main()
