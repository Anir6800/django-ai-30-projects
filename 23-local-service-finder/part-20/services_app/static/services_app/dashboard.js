const BRAND = getComputedStyle(document.documentElement).getPropertyValue("--brand").trim();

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

drawChart("status-chart", "status-data", "bar", {
  scales: { y: { beginAtZero: true, ticks: { precision: 0 }, title: { display: true, text: "Bookings" } } },
});
drawChart("price-chart", "price-data", "bar", {
  indexAxis: "y",
  scales: { x: { beginAtZero: true, title: { display: true, text: "Rupees per hour" } } },
});
