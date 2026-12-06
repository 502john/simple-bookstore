// Admin screen (#admin): three sections, top to bottom.

import { showScreen } from "../helpers.js";
import { loadManageBooks } from "./manage.js";
import { loadExplore } from "./explore.js";
import { loadFaq } from "./faq.js";

export async function showAdmin() {
  showScreen("admin");
  await Promise.all([
    loadManageBooks(), // 1. Manage books
    loadExplore(),     // 2. Database
    loadFaq(),         // 3. Admin FAQ
  ]);
}
