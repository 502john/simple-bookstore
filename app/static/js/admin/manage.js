// Admin 1 · Manage books: the books table, and the delete popup.

import { api, authorNames, categoryNames, coverColor, esc, money, plural } from "../helpers.js";
import { showAdmin } from "./admin.js";

let bookToDelete = null; // book shown in the delete popup

export async function loadManageBooks() {
  const books = await api("/api/books");

  document.getElementById("manage-count").textContent = plural(books.length, "book");
  document.getElementById("manage-rows").innerHTML = books.map((book) => `
    <tr>
      <td><div class="cover cover-spine ${coverColor(book)}"></div></td>
      <td class="title-cell">${esc(book.title)}</td>
      <td>${esc(authorNames(book))}</td>
      <td>${esc(categoryNames(book))}</td>
      <td>${money(book.price)}</td>
      <td>${book.stockQuantity}</td>
      <td>
        <div class="row-buttons">
          <a class="button small" href="#edit/${encodeURIComponent(book.ISBN)}">Edit</a>
          <button class="button small danger-outline" data-isbn="${esc(book.ISBN)}">Delete</button>
        </div>
      </td>
    </tr>
  `).join("");

  document.querySelectorAll("#manage-rows [data-isbn]").forEach((button) => {
    const book = books.find((b) => b.ISBN === button.dataset.isbn);
    button.onclick = () => askDelete(book);
  });
}

function askDelete(book) {
  bookToDelete = book;
  document.getElementById("delete-cover").className = `cover cover-tiny ${coverColor(book)}`;
  document.getElementById("delete-title").textContent = `Delete "${book.title}"?`;
  document.getElementById("delete-message").textContent = "It will be removed from the shelf. This can't be undone.";
  document.getElementById("delete-confirm").hidden = false;
  document.getElementById("delete-cancel").textContent = "Keep it";
  document.getElementById("delete-dialog").showModal();
}

async function confirmDelete() {
  try {
    await api(`/api/books/${encodeURIComponent(bookToDelete.ISBN)}`, { method: "DELETE" });
    document.getElementById("delete-dialog").close();
    showAdmin(); // refresh all three sections, since the data changed
  } catch (error) {
    // For example: "This book has orders or reviews, so it can't be deleted."
    document.getElementById("delete-message").textContent = error.message;
    document.getElementById("delete-confirm").hidden = true;
    document.getElementById("delete-cancel").textContent = "OK";
  }
}

document.getElementById("delete-confirm").onclick = confirmDelete;
document.getElementById("delete-cancel").onclick = () => document.getElementById("delete-dialog").close();
