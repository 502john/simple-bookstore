// Book screen (#book/ISBN): one book with its reviews.

import { api, authorNames, categoryNames, coverColor, esc, money, showScreen } from "./helpers.js";

export async function showBook(isbn) {
  showScreen("book");
  const book = await api(`/api/books/${encodeURIComponent(isbn)}`);

  const stock = book.stockQuantity > 0
    ? `<span class="chip in-stock">${book.stockQuantity} in stock</span>`
    : `<span class="chip sold-out">Out of stock</span>`;

  const reviews = book.reviews.length
    ? book.reviews.map((r) => `
        <div class="review">
          <div class="review-name">${esc(r.name)}</div>
          <p class="review-comment">"${esc(r.userComment)}"</p>
        </div>`).join("")
    : `<p class="muted">No reviews yet.</p>`;

  document.getElementById("book-detail").innerHTML = `
    <div class="cover cover-large ${coverColor(book)}">${esc(book.title)}</div>
    <div class="book-info">
      <div>
        <div class="category-label">${esc(categoryNames(book))}</div>
        <h1>${esc(book.title)}</h1>
        <p class="author-line">by ${esc(authorNames(book) || "Unknown author")}</p>
      </div>
      <div class="chips">
        <span class="chip">${money(book.price)}</span>
        <span class="chip">${book.publicationYear}</span>
        ${stock}
      </div>
      <h2>Reviews</h2>
      ${reviews}
      <p class="muted">ISBN ${esc(book.ISBN)}</p>
    </div>
  `;
}
