// Small helpers shared by every screen.

const COVER_COLORS = ["lavender", "mint", "peach", "sky", "butter"];

// Call the API. Throws an Error with the server's message if the request fails.
export async function api(path, options = {}) {
  const response = await fetch(path, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    throw new Error(typeof body.detail === "string" ? body.detail : "Something went wrong.");
  }
  return response.status === 204 ? null : response.json();
}

// Escape text before putting it into HTML, so a title like "<b>" shows as text.
export function esc(value) {
  const div = document.createElement("div");
  div.textContent = value ?? "";
  return div.innerHTML;
}

// Cover color comes from the book's first category.
export function coverColor(book) {
  const first = book.categories?.[0];
  return COVER_COLORS[(first ? first.categoryID : 0) % COVER_COLORS.length];
}

// A book can have several authors and categories: show them as "A, B".
export function authorNames(book) {
  return book.authors.map((a) => a.authorName).join(", ");
}

export function categoryNames(book) {
  return book.categories.map((c) => c.categoryName).join(", ");
}

export function money(price) {
  return "$" + Number(price).toFixed(2);
}

export function plural(count, word) {
  return `${count} ${word}${count === 1 ? "" : "s"}`;
}

// Any query result as an HTML table (used by the Admin FAQ).
export function renderTable(columns, rows, emptyMessage) {
  if (!rows.length) {
    return `<div class="table-card"><p class="muted empty-answer">${esc(emptyMessage)}</p></div>`;
  }
  return `
    <div class="table-card">
      <table>
        <thead><tr>${columns.map((c) => `<th>${esc(c)}</th>`).join("")}</tr></thead>
        <tbody>${rows.map((row) => `<tr>${row.map((v) => `<td>${esc(v)}</td>`).join("")}</tr>`).join("")}</tbody>
      </table>
    </div>`;
}

// Show one <section class="screen"> and hide the rest.
export function showScreen(name) {
  for (const screen of document.querySelectorAll(".screen")) {
    screen.hidden = screen.id !== `${name}-screen`;
  }
  for (const link of document.querySelectorAll("[data-nav]")) {
    link.classList.toggle("active", link.dataset.nav === name);
  }
  window.scrollTo(0, 0);
}
