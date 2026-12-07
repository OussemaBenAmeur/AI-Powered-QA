"""Evaluation-only defects and independent witness tests. Never included in LLM prompts."""
from dataclasses import dataclass
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class Mutation:
    id: str
    name: str
    requirement: str
    original: str
    replacement: str
    witness: str


CATALOG = [
    Mutation('M01', 'Prix négatif accepté', 'EF-10',
             "priceText === '' || isNaN(price) || price <= 0",
             "priceText === '' || isNaN(price) || price === 0",
             "await page.fill('#product-name','Webcam'); await page.fill('#product-price','-5');"
             "await page.click('#save-btn'); await expect(page.locator('#form-error')).toHaveText('Le prix doit être un nombre positif');"),
    Mutation('M02', 'Recherche sensible à la casse', 'EF-11',
             'p.name.toLowerCase().includes(q)', 'p.name.includes(q)',
             "await page.fill('#search','souris'); await expect(rows(page)).toHaveCount(1);"),
    Mutation('M03', 'Mauvais mot de passe accepté', 'EF-03',
             'password === USER.password', 'password.length > 0',
             "await page.click('#logout-btn'); await page.fill('#username','admin');"
             "await page.fill('#password','faux'); await page.click('#login-btn');"
             "await expect(page.locator('#products-section')).toBeHidden();"),
    Mutation('M04', 'Identifiant non vérifié', 'EF-03',
             'username === USER.username && password === USER.password',
             'password === USER.password',
             "await page.click('#logout-btn'); await page.fill('#username','intrus');"
             "await page.fill('#password','admin123'); await page.click('#login-btn');"
             "await expect(page.locator('#login-error')).toHaveText('Identifiants invalides');"),
    Mutation('M05', "Espaces de l'identifiant non nettoyés", 'EF-01',
             "$('username').value.trim()", "$('username').value",
             "await page.click('#logout-btn'); await page.fill('#username','  admin  ');"
             "await page.fill('#password','admin123'); await page.click('#login-btn');"
             "await expect(page.locator('#products-section')).toBeVisible();"),
    Mutation('M06', 'Nom composé uniquement d’espaces accepté', 'EF-09',
             "$('product-name').value.trim()", "$('product-name').value",
             "await page.fill('#product-name','   '); await page.fill('#product-price','10');"
             "await page.click('#save-btn'); await expect(page.locator('#form-error')).toHaveText('Le nom est obligatoire');"),
    Mutation('M07', 'Espaces de recherche non nettoyés', 'EF-11',
             'query.trim().toLowerCase()', 'query.toLowerCase()',
             "await page.fill('#search','  souris  '); await expect(rows(page)).toHaveCount(1);"),
    Mutation('M08', 'Produits perdus au rechargement', 'EF-06',
             'const sessionUser = sessionStorage.getItem(SESSION_KEY);',
             'localStorage.removeItem(STORAGE_KEY);\nconst sessionUser = sessionStorage.getItem(SESSION_KEY);',
             "await page.fill('#product-name','Webcam'); await page.fill('#product-price','40');"
             "await page.click('#save-btn'); await page.reload();"
             "await expect(rows(page).filter({hasText:'Webcam'})).toHaveCount(1);"),
    Mutation('M09', 'Déconnexion non persistante', 'EF-04',
             'sessionStorage.removeItem(SESSION_KEY);', '/* session conservée par erreur */',
             "await page.click('#logout-btn'); await page.reload();"
             "await expect(page.locator('#login-section')).toBeVisible();"),
    Mutation('M10', 'Annulation enregistre le nom modifié', 'EF-13',
             "$('cancel-btn').addEventListener('click', resetForm);",
             "$('cancel-btn').addEventListener('click', () => { const ps=loadProducts(); "
             "const p=ps.find(x=>x.id===editingId); if(p) p.name=$('product-name').value; "
             "saveProducts(ps); resetForm(); renderProducts(); });",
             "await rows(page).filter({hasText:'Souris sans fil'}).getByRole('button',{name:'Modifier'}).click();"
             "await page.fill('#product-name','Changement abandonné'); await page.click('#cancel-btn');"
             "await expect(rows(page).filter({hasText:'Souris sans fil'})).toHaveCount(1);"),
    Mutation('M11', 'Recherche limitée au préfixe', 'EF-11',
             'p.name.toLowerCase().includes(q)', 'p.name.toLowerCase().startsWith(q)',
             "await page.fill('#search','ris'); await expect(rows(page)).toHaveCount(1);"
             "await expect(rows(page)).toContainText('Souris sans fil');"),
    Mutation('M12', 'Plafond de prix injustifié', 'EF-10',
             "priceText === '' || isNaN(price) || price <= 0",
             "priceText === '' || isNaN(price) || price <= 0 || price > 100",
             "await page.fill('#product-name','Écran premium'); await page.fill('#product-price','200.25');"
             "await page.click('#save-btn'); await expect(rows(page).filter({hasText:'Écran premium'})).toHaveCount(1);"),
    Mutation('M13', 'Suppression du premier produit à la place du produit choisi', 'EF-08',
             'deleteProduct(p.id)', 'deleteProduct(products[0].id)',
             "await rows(page).filter({hasText:'Souris sans fil'}).getByRole('button',{name:'Supprimer'}).click();"
             "await expect(rows(page).filter({hasText:'Souris sans fil'})).toHaveCount(0);"
             "await expect(rows(page).filter({hasText:'Clavier mécanique'})).toHaveCount(1);"),
]


def build(directory):
    directory.mkdir(parents=True, exist_ok=True)
    witnesses = []
    for mutation in CATALOG:
        variant = directory / mutation.id
        shutil.copytree(ROOT / 'app', variant)
        path = variant / 'app.js'
        source = path.read_text()
        if source.count(mutation.original) != 1:
            raise RuntimeError(f'{mutation.id} : substitution ambiguë ou absente')
        path.write_text(source.replace(mutation.original, mutation.replacement))
        subprocess.run(['node', '--check', str(path)], check=True, capture_output=True)
        witness = directory / f'W{mutation.id[1:]}.spec.js'
        witness.write_text("const {test, expect} = require('@playwright/test');\n"
                           "const rows = page => page.locator('#product-list tr');\n"
                           f"test('W{mutation.id[1:]} - {mutation.id}', async ({{page}}) => {{\n"
                           "await page.goto('/'); await page.fill('#username','admin');"
                           "await page.fill('#password','admin123'); await page.click('#login-btn');\n"
                           + mutation.witness + '\n});\n')
        witnesses.append(witness)
    return witnesses
