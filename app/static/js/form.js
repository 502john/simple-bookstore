// Add / Edit screen (#add, #edit/ISBN): one form that creates or updates a book.

import { api, coverColor, esc, showScreen } from "./helpers.js";

// isbn is empty when adding a new book
export async function showForm(isbn) {
  showScreen("form");
  const form = document.getElementById("book-form");
  form.reset();
  document.getElementById("form-error").textContent = "";

  const [authors, categories] = await Promise.all([api("/api/authors"), api("/api/categories")]);
  const book = isbn ? await api(`/api/books/${encodeURIComponent(isbn)}`) : null;
  document.getElementById("form-title").textContent = book ? "Edit book" : "Add book";
  form.ISBN.readOnly = Boolean(book); // the ISBN is the key, so it can't change after creation

  if (book) {
    for (const field of ["title", "ISBN", "publicationYear", "price", "stockQuantity"]) {
      form[field].value = book[field] ?? "";
    }
  }

  // One checkbox per author and category; the book's current ones start checked
  const hasAuthor = (id) => book?.authors.some((a) => a.authorID === id);
  const hasCategory = (id) => book?.categories.some((c) => c.categoryID === id);
  document.getElementById("author-checks").innerHTML = authors
    .map((a) => checkbox("authorIDs", a.authorID, a.authorName, hasAuthor(a.authorID))).join("");
  document.getElementById("category-checks").innerHTML = categories
    .map((c) => checkbox("categoryIDs", c.categoryID, c.categoryName, hasCategory(c.categoryID))).join("");

  const cover = document.getElementById("form-cover");
  cover.className = `cover cover-medium ${book ? coverColor(book) : ""}`;
  cover.textContent = book ? book.title : "New book";
}

function checkbox(name, value, label, checked) {
  return `<label class="check"><input type="checkbox" name="${name}" value="${value}" ${checked ? "checked" : ""}>${esc(label)}</label>`;
}

// Values of the checked boxes, e.g. [2, 4]
function checkedValues(form, name) {
  return [...form.querySelectorAll(`[name="${name}"]:checked`)].map((box) => Number(box.value));
}

async function saveForm(event) {
  event.preventDefault();
  const form = event.target;
  const error = document.getElementById("form-error");
  const book = {
    ISBN: form.ISBN.value.trim(),
    title: form.title.value.trim(),
    authorIDs: checkedValues(form, "authorIDs"),
    categoryIDs: checkedValues(form, "categoryIDs"),
    publicationYear: Number(form.publicationYear.value),
    price: Number(form.price.value),
    stockQuantity: Number(form.stockQuantity.value),
  };
  const isEdit = form.ISBN.readOnly;

  if (!book.authorIDs.length || !book.categoryIDs.length) {
    error.textContent = "Pick at least one author and one category.";
    return;
  }

  try {
    if (isEdit) {
      await api(`/api/books/${encodeURIComponent(book.ISBN)}`, { method: "PUT", body: JSON.stringify(book) });
    } else {
      await api("/api/books", { method: "POST", body: JSON.stringify(book) });
    }
    location.hash = "#admin";
  } catch (problem) {
    error.textContent = problem.message;
  }
}

document.getElementById("book-form").onsubmit = saveForm;
