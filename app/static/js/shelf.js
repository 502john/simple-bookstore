// Shelf screen (#shelf): every book as a card, with category filter pills.

import { api, authorNames, coverColor, esc, money, plural, showScreen } from "./helpers.js";

let shelfFilter = "All"; // category name chosen on the shelf

export async function showShelf() {
  showScreen("shelf");
  const books = await api("/api/books");

  const categories = ["All", ...new Set(books.flatMap((b) => b.categories.map((c) => c.categoryName)))];
  document.getElementById("category-pills").innerHTML = categories
    .map((name) => `<button class="button pill ${name === shelfFilter ? "active" : ""}">${esc(name)}</button>`)
    .join("");
  document.querySelectorAll("#category-pills button").forEach((pill, i) => {
    pill.onclick = () => { shelfFilter = categories[i]; showShelf(); };
  });

  const shown = books.filter((b) => shelfFilter === "All" || b.categories.some((c) => c.categoryName === shelfFilter));
  document.getElementById("shelf-count").textContent = `${plural(shown.length, "book")} · tap one to open it`;
  document.getElementById("book-grid").innerHTML = shown.map((book) => `
    <a class="book-card" href="#book/${encodeURIComponent(book.ISBN)}">
      <div class="cover ${coverColor(book)}">${esc(book.title)}</div>
      <div class="book-card-text">
        <span class="book-card-title">${esc(book.title)}</span>
        <span class="book-card-author">${esc(authorNames(book) || "Unknown author")}</span>
        <span class="book-card-price">${money(book.price)}</span>
      </div>
    </a>
  `).join("");
}
