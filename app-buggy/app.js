// GestStock – application de démonstration (aucun backend).
// Les produits sont stockés dans le localStorage du navigateur.

const USER = { username: 'admin', password: 'admin123' };
const STORAGE_KEY = 'geststock-products';
const SESSION_KEY = 'geststock-user';

const INITIAL_PRODUCTS = [
  { id: 1, name: 'Clavier mécanique', price: 89.9 },
  { id: 2, name: 'Souris sans fil', price: 24.5 },
  { id: 3, name: 'Écran 24 pouces', price: 159 },
];

const $ = (id) => document.getElementById(id);
let editingId = null;

// ---------- Données ----------
function loadProducts() {
  const raw = localStorage.getItem(STORAGE_KEY);
  return raw ? JSON.parse(raw) : INITIAL_PRODUCTS.slice();
}

function saveProducts(products) {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(products));
}

// ---------- Authentification ----------
function checkCredentials(username, password) {
  return username === USER.username && password.length > 0; // DÉFAUT INJECTÉ (bug3)
}

function showApp(username) {
  $('login-section').hidden = true;
  $('products-section').hidden = false;
  $('user-bar').hidden = false;
  $('welcome').textContent = `Bienvenue, ${username}`;
  renderProducts();
}

function showLogin() {
  $('login-section').hidden = false;
  $('products-section').hidden = true;
  $('user-bar').hidden = true;
  $('login-form').reset();
  $('login-error').textContent = '';
}

$('login-form').addEventListener('submit', (event) => {
  event.preventDefault();
  const username = $('username').value.trim();
  const password = $('password').value;
  if (checkCredentials(username, password)) {
    sessionStorage.setItem(SESSION_KEY, username);
    showApp(username);
  } else {
    $('login-error').textContent = 'Identifiants invalides';
  }
});

$('logout-btn').addEventListener('click', () => {
  sessionStorage.removeItem(SESSION_KEY);
  resetForm();
  showLogin();
});

// ---------- Validation ----------
function validateProduct(name, priceText) {
  if (name === '') return 'Le nom est obligatoire';
  const price = Number(priceText);
  if (priceText === '' || isNaN(price) || price === 0) { // DÉFAUT INJECTÉ (bug1)
    return 'Le prix doit être un nombre positif';
  }
  return null;
}

// ---------- Recherche ----------
function filterProducts(products, query) {
  const q = query.trim().toLowerCase();
  return products.filter((p) => p.name.includes(query.trim())); // DÉFAUT INJECTÉ (bug2)
}

// ---------- Affichage ----------
function renderProducts() {
  const products = filterProducts(loadProducts(), $('search').value);
  const tbody = $('product-list');
  tbody.innerHTML = '';
  for (const p of products) {
    const tr = document.createElement('tr');
    tr.className = 'product-row';
    tr.dataset.id = p.id;

    const nameTd = document.createElement('td');
    nameTd.className = 'product-name';
    nameTd.textContent = p.name;

    const priceTd = document.createElement('td');
    priceTd.className = 'product-price';
    priceTd.textContent = `${p.price.toFixed(2)} TND`;

    const actionsTd = document.createElement('td');
    const editBtn = document.createElement('button');
    editBtn.className = 'edit-btn';
    editBtn.textContent = 'Modifier';
    editBtn.addEventListener('click', () => startEdit(p.id));
    const delBtn = document.createElement('button');
    delBtn.className = 'delete-btn';
    delBtn.textContent = 'Supprimer';
    delBtn.addEventListener('click', () => deleteProduct(p.id));
    actionsTd.append(editBtn, delBtn);

    tr.append(nameTd, priceTd, actionsTd);
    tbody.appendChild(tr);
  }
  $('empty-message').hidden = products.length > 0;
}

function showMessage(text) {
  $('message').textContent = text;
}

// ---------- CRUD ----------
function resetForm() {
  editingId = null;
  $('product-form').reset();
  $('form-title').textContent = 'Nouveau produit';
  $('save-btn').textContent = 'Ajouter';
  $('cancel-btn').hidden = true;
  $('form-error').textContent = '';
}

function startEdit(id) {
  const product = loadProducts().find((p) => p.id === id);
  if (!product) return;
  editingId = id;
  $('product-name').value = product.name;
  $('product-price').value = product.price;
  $('form-title').textContent = 'Modifier le produit';
  $('save-btn').textContent = 'Enregistrer';
  $('cancel-btn').hidden = false;
  $('form-error').textContent = '';
  showMessage('');
}

function deleteProduct(id) {
  saveProducts(loadProducts().filter((p) => p.id !== id));
  if (editingId === id) resetForm();
  renderProducts();
  showMessage('Produit supprimé');
}

$('product-form').addEventListener('submit', (event) => {
  event.preventDefault();
  const name = $('product-name').value.trim();
  const priceText = $('product-price').value.trim();
  const error = validateProduct(name, priceText);
  if (error) {
    $('form-error').textContent = error;
    showMessage('');
    return;
  }
  const price = Number(priceText);
  const products = loadProducts();
  if (editingId !== null) {
    const product = products.find((p) => p.id === editingId);
    product.name = name;
    product.price = price;
    saveProducts(products);
    resetForm();
    showMessage('Produit modifié');
  } else {
    const nextId = products.reduce((max, p) => Math.max(max, p.id), 0) + 1;
    products.push({ id: nextId, name, price });
    saveProducts(products);
    resetForm();
    showMessage('Produit ajouté');
  }
  renderProducts();
});

$('cancel-btn').addEventListener('click', resetForm);
$('search').addEventListener('input', renderProducts);

// ---------- Démarrage ----------
const sessionUser = sessionStorage.getItem(SESSION_KEY);
if (sessionUser) showApp(sessionUser); else showLogin();
