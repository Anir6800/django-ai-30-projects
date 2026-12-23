const BRAND = "#15803d";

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

drawChart("month-chart", "month-data", "line", {
  scales: { y: { min: 0, title: { display: true, text: "Rupees" } } },
});
drawChart("category-chart", "category-data", "bar", {
  indexAxis: "y",
  scales: { x: { title: { display: true, text: "Rupees" } } },
});
