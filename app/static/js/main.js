document.addEventListener("DOMContentLoaded", () => {
  /* 🔙 BOTÓN VOLVER ATRÁS */
  const backButton = document.getElementById("backButton");
  if (backButton) {
    backButton.addEventListener("click", () => {
      if (window.history.length > 1) {
        window.history.back();
      } else {
        window.location.href = "/"; // fallback al inicio
      }
    });
  }

  /* 🌙☀️ BOTÓN CAMBIO DE TEMA */
  const themeToggle = document.getElementById("themeToggle");
  const body = document.body;
  const savedTheme = localStorage.getItem("theme") || "dark";

  body.classList.add(savedTheme + "-theme");
  themeToggle.textContent = savedTheme === "dark" ? "🌙" : "☀️";

  themeToggle.addEventListener("click", () => {
    const isDark = body.classList.contains("dark-theme");
    body.classList.toggle("dark-theme", !isDark);
    body.classList.toggle("light-theme", isDark);
    localStorage.setItem("theme", isDark ? "light" : "dark");
    themeToggle.textContent = isDark ? "☀️" : "🌙";
  });
});
