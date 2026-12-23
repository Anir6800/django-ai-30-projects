const BRAND = "#be185d";

function readData(id) {
  const element = document.getElementById(id);
  return element ? JSON.parse(element.textContent) : null;
}

function drawChart(canvasId, dataId, type, options) {
  const data = readData(dataId);
  if (!data) return;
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

drawChart("intent-chart", "intent-data", "bar", {
  indexAxis: "y",
  scales: { x: { ticks: { precision: 0 }, title: { display: true, text: "Replies" } } },
});
drawChart("tone-chart", "tone-data", "bar", {
  scales: { y: { ticks: { precision: 0 }, title: { display: true, text: "Replies" } } },
});
