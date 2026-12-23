// Shows a "please wait" box while the server prepares an answer.
// Use it on any form: <form data-wait="Making your plan...">
document.querySelectorAll("form[data-wait]").forEach((form) => {
  form.addEventListener("submit", () => {
    const box = document.createElement("div");
    box.className = "wait-box";
    box.setAttribute("role", "status");
    box.textContent = form.dataset.wait;
    document.body.append(box);
    form.querySelectorAll("button").forEach((button) => { button.disabled = true; });
  });
});
// The browser's Back button can show an old copy of the page. Remove the box there.
window.addEventListener("pageshow", () => {
  document.querySelectorAll(".wait-box").forEach((box) => box.remove());
  document.querySelectorAll("form[data-wait] button").forEach((button) => { button.disabled = false; });
});
