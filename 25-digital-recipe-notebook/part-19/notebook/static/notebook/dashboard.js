const BRAND = "#15803d";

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

const options = { indexAxis: "y", scales: { x: { beginAtZero: true, ticks: { precision: 0 } } } };
drawChart("dish-chart", "dish-data", "bar", options);
drawChart("food-chart", "food-data", "bar", options);
