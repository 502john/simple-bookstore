// Admin 2 · Database: view any table. Click a column name to sort, use the dropdowns to filter.

import { api, esc } from "../helpers.js";

let table = { columns: [], rows: [] }; // the table being shown
let sortColumn = null;                 // column index to sort by
let sortAscending = true;
let filters = {};                      // column index → chosen value

export async function loadExplore() {
  const select = document.getElementById("explore-table");
  if (!select.options.length) {
    const names = await api("/api/tables");
    select.innerHTML = names.map((name) => `<option>${esc(name)}</option>`).join("");
    select.value = "BOOK";
  }
  await showTable(select.value);
}

async function showTable(name) {
  table = await api(`/api/tables/${name}`);
  sortColumn = null;
  sortAscending = true;
  filters = {};
  drawTable();
}

function sortBy(column) {
  sortAscending = sortColumn === column ? !sortAscending : true; // clicking again flips the order
  sortColumn = column;
  drawTable();
}

function filterBy(column, value) {
  if (value === "") delete filters[column];
  else filters[column] = value;
  drawTable();
}

// Cell value as text (empty cells become "")
function text(value) {
  return String(value ?? "");
}

// Compare as numbers when both look like numbers, otherwise as text: 5 comes before 19
function compare(a, b) {
  return text(a).localeCompare(text(b), undefined, { numeric: true });
}

// Rows that match every chosen filter, in the chosen order
function visibleRows() {
  const rows = table.rows.filter((row) =>
    Object.entries(filters).every(([column, value]) => text(row[column]) === value));

  if (sortColumn !== null) {
    rows.sort((a, b) => (sortAscending ? 1 : -1) * compare(a[sortColumn], b[sortColumn]));
  }
  return rows;
}

// The dropdown under a column header: "All" plus every value in that column
function filterDropdown(column) {
  const values = [...new Set(table.rows.map((row) => text(row[column])))].sort(compare);
  const options = values.map((v) =>
    `<option value="${esc(v)}" ${filters[column] === v ? "selected" : ""}>${esc(v)}</option>`);
  return `<select class="column-filter" data-column="${column}"><option value="">All</option>${options.join("")}</select>`;
}

function drawTable() {
  const rows = visibleRows();
  const arrow = sortAscending ? " ▲" : " ▼";

  document.getElementById("explore-count").textContent = `Showing ${rows.length} of ${table.rows.length} rows`;
  document.getElementById("explore-result").innerHTML = `
    <div class="table-card">
      <table>
        <thead>
          <tr>${table.columns.map((name, i) => `
            <th><button class="sort-button" data-column="${i}">${esc(name)}${sortColumn === i ? arrow : ""}</button></th>`).join("")}
          </tr>
          <tr>${table.columns.map((_, i) => `<th>${filterDropdown(i)}</th>`).join("")}</tr>
        </thead>
        <tbody>${rows.map((row) => `<tr>${row.map((v) => `<td>${esc(v)}</td>`).join("")}</tr>`).join("")}</tbody>
      </table>
    </div>`;

  document.querySelectorAll("#explore-result .sort-button").forEach((button) => {
    button.onclick = () => sortBy(Number(button.dataset.column));
  });
  document.querySelectorAll("#explore-result .column-filter").forEach((dropdown) => {
    dropdown.onchange = () => filterBy(Number(dropdown.dataset.column), dropdown.value);
  });
}

document.getElementById("explore-table").onchange = (event) => showTable(event.target.value);
