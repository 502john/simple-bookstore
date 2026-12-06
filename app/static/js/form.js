// Add / Edit screen (#add, #edit/ISBN): one form that creates or updates a book.

import { api, coverColor, esc, showScreen } from "./helpers.js";

// isbn is empty when adding a new book
export async function showForm(isbn) {
  showScreen("form");
  const form = document.getElementById("book-form");
  form.reset();
  document.getElementById("form-error").textContent = "";

  const [authors, categories] = await Promise.all([api("/api/authors"), api("/api/categories")]);
  document.getElementById("author-select").innerHTML = authors
    .map((a) => `<option value="${a.authorID}">${esc(a.authorName)}</option>`).join("");
  document.getElementById("category-select").innerHTML = categories
    .map((c) => `<option value="${c.categoryID}">${esc(c.categoryName)}</option>`).join("");

  const book = isbn ? await api(`/api/books/${encodeURIComponent(isbn)}`) : null;
  document.getElementById("form-title").textContent = book ? "Edit book" : "Add book";
  form.ISBN.readOnly = Boolean(book); // the ISBN is the key, so it can't change after creation

  if (book) {
    for (const field of ["title", "ISBN", "authorID", "categoryID", "publicationYear", "price", "stockQuantity"]) {
      form[field].value = book[field] ?? "";
    }
  }

  const cover = document.getElementById("form-cover");
  cover.className = `cover cover-medium ${book ? coverColor(book) : ""}`;
  cover.textContent = book ? book.title : "New book";
}

async function saveForm(event) {
  event.preventDefault();
  const form = event.target;
  const book = {
    ISBN: form.ISBN.value.trim(),
    title: form.title.value.trim(),
    authorID: Number(form.authorID.value),
    categoryID: Number(form.categoryID.value),
    publicationYear: Number(form.publicationYear.value),
    price: Number(form.price.value),
    stockQuantity: Number(form.stockQuantity.value),
  };
  const isEdit = form.ISBN.readOnly;

  try {
    if (isEdit) {
      await api(`/api/books/${encodeURIComponent(book.ISBN)}`, { method: "PUT", body: JSON.stringify(book) });
    } else {
      await api("/api/books", { method: "POST", body: JSON.stringify(book) });
    }
    location.hash = "#admin";
  } catch (error) {
    document.getElementById("form-error").textContent = error.message;
  }
}

document.getElementById("book-form").onsubmit = saveForm;
