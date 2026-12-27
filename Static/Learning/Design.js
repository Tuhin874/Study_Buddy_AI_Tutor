
// =========================================
// STUDY BUDDY - DESIGN SYSTEM
// DARK / LIGHT THEME SWITCHER
// =========================================

const designHtml = document.documentElement;

const themeToggle = document.getElementById("themeToggle");
const themeIcon = document.getElementById("themeIcon");


// =========================================
// LOAD SAVED THEME
// =========================================

const savedTheme = localStorage.getItem("study-buddy-theme");

if (savedTheme === "dark" || savedTheme === "light") {
    designHtml.dataset.theme = savedTheme;
}


// =========================================
// UPDATE THEME ICON
// =========================================

function updateThemeIcon() {

    if (!themeIcon) return;

    themeIcon.textContent =
        designHtml.dataset.theme === "dark" ? "☀️" : "🌙";
}

updateThemeIcon();



// =========================================
// TOGGLE DARK / LIGHT THEME
// =========================================

themeToggle?.addEventListener("click", () => {

    const currentTheme = designHtml.dataset.theme;

    const newTheme =
        currentTheme === "dark" ? "light" : "dark";

    designHtml.dataset.theme = newTheme;

    localStorage.setItem("study-buddy-theme", newTheme);

    updateThemeIcon();

});





// DASHBOARD AND ADAPTIVE LEARNING PROGRESS BARS
document.addEventListener("DOMContentLoaded", () => {
    document.querySelectorAll(".progress-fill").forEach((bar) => {
        const progress = Number(bar.dataset.progress);
        const safeProgress = Math.min(100, Math.max(0, progress || 0));

        bar.style.width = `${safeProgress}%`;
    });
});

