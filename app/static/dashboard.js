"use strict";
document.querySelectorAll("form[data-api]").forEach(form => {
  form.addEventListener("submit", async event => {
    event.preventDefault();
    const button = form.querySelector("button");
    const error = form.querySelector("[role=alert]");
    button.disabled = true;
    error.textContent = "";
    try {
      const response = await fetch(form.dataset.api, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-CSRF-Token": document.querySelector("meta[name=csrf-token]").content,
        },
        body: JSON.stringify(Object.fromEntries(new FormData(form))),
      });
      const data = await response.json();
      if (!response.ok) throw new Error(typeof data.detail === "string" ? data.detail : "Check the form fields.");
      document.getElementById("generated").value = data.pixel_html || data.url;
      document.getElementById("result").hidden = false;
      const detail = document.getElementById("email-detail");
      if (detail) detail.href = "/emails/" + data.id;
    } catch (problem) {
      error.textContent = problem.message;
    } finally {
      button.disabled = false;
    }
  });
});
document.querySelectorAll("[data-copy]").forEach(button => {
  const initial = button.textContent;
  let resetFeedback;
  button.addEventListener("click", async () => {
    const field = document.getElementById(button.dataset.copy);
    clearTimeout(resetFeedback);
    try {
      await navigator.clipboard.writeText(field.value);
      button.textContent = "Copied";
    } catch {
      field.focus();
      field.select();
      button.textContent = "Selected";
    }
    resetFeedback = setTimeout(() => { button.textContent = initial; }, 1400);
  });
});
const chart = document.getElementById("activity");
if (chart && window.Chart) {
  chart.hidden = false;
  new Chart(chart, {
    type: "bar",
    data: {
      labels: ["Opens", "Clicks"],
      datasets: [{data: [Number(chart.dataset.opens), Number(chart.dataset.clicks)],
        backgroundColor: ["#5eead4", "#818cf8"], borderRadius: 8}],
    },
    options: {plugins: {legend: {display: false}}, scales: {y: {beginAtZero: true, ticks: {precision: 0}}}},
  });
  document.getElementById("activity-fallback").hidden = true;
}

const eventTime = new Intl.DateTimeFormat(undefined, {
  year: "numeric", month: "short", day: "numeric", hour: "numeric",
  minute: "2-digit", second: "2-digit", timeZoneName: "short",
});
document.querySelectorAll("time[data-local]").forEach(time => {
  time.title = time.dateTime;
  time.textContent = eventTime.format(new Date(time.dateTime));
});
