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

const wholeNumbers = { beginAtZero: true, ticks: { precision: 0 } };
drawChart("group-chart", "group-data", "bar", {
  scales: { y: { ...wholeNumbers, title: { display: true, text: "Donors" } } },
});
drawChart("answer-chart", "answer-data", "bar", {
  indexAxis: "y",
  scales: { x: { ...wholeNumbers, title: { display: true, text: "Requests" } } },
});
