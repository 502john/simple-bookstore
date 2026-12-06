// Start-up and routing. The URL hash picks the screen:
//   #shelf · #book/ISBN · #admin · #add · #edit/ISBN

import { showShelf } from "./shelf.js";
import { showBook } from "./book.js";
import { showForm } from "./form.js";
import { showAdmin } from "./admin/admin.js";

// "#book/123" → screen "book", id "123"
function route() {
  const [screen, id] = location.hash.slice(1).split("/").map(decodeURIComponent);
  const screens = {
    book: () => showBook(id),
    admin: showAdmin,
    add: () => showForm(""),
    edit: () => showForm(id),
  };
  (screens[screen] ?? showShelf)().catch((error) => alert(error.message));
}

window.onhashchange = route;
route();
