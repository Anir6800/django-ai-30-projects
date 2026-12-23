const BRAND = "#4338ca";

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

const whole = { ticks: { precision: 0 }, title: { display: true, text: "Items" } };
drawChart("place-chart", "place-data", "bar", { indexAxis: "y", scales: { x: whole } });
drawChart("category-chart", "category-data", "bar", { scales: { y: whole } });
