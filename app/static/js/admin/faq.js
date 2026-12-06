// Admin 3 · Admin FAQ: pick one of the 10 report questions and see its answer.

import { api, esc, renderTable } from "../helpers.js";

export async function loadFaq() {
  const select = document.getElementById("faq-select");
  if (select.options.length === 1) {
    const reports = await api("/api/reports");
    select.innerHTML += reports
      .map((r) => `<option value="${r.id}">${r.id}. ${esc(r.question)}</option>`).join("");
  }
  await showAnswer(select.value); // refresh the open answer, since the data may have changed
}

async function showAnswer(number) {
  const answer = document.getElementById("faq-answer");
  if (!number) {
    answer.innerHTML = "";
    return;
  }
  const report = await api(`/api/reports/${number}`);

  answer.innerHTML = `
    <div class="faq-answer">
      ${renderTable(report.columns, report.rows, "No rows match this question right now.")}
      <details>
        <summary>Show SQL</summary>
        <pre>${esc(report.sql)}</pre>
      </details>
    </div>
  `;
}

document.getElementById("faq-select").onchange = (event) => showAnswer(event.target.value);
