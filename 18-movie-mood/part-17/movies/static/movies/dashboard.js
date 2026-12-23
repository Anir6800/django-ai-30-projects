const BRAND = "#ffcf56";
Chart.defaults.color = "#f3e9e0"; // light text on the dark page
Chart.defaults.borderColor = "#46343a";

function drawChart(canvasId, dataId, type, options) {
  const element = document.getElementById(dataId);
  if (!element) return;
  const data = JSON.parse(element.textContent);
  new Chart(document.getElementById(canvasId), {
    type: type,
    data: {
      labels: data.labels,
      datasets: [{ data: data.values, borderColor: BRAND, backgroundColor: BRAND }],
    },
    options: {
      maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      ...options,
    },
  });
}

drawChart("genre-chart", "genre-data", "bar", {
  indexAxis: "y",
  scales: { x: { beginAtZero: true, ticks: { precision: 0 }, title: { display: true, text: "Films" } } },
});
drawChart("mood-chart", "mood-data", "bar", {
  scales: { y: { beginAtZero: true, ticks: { precision: 0 }, title: { display: true, text: "Times chosen" } } },
});
