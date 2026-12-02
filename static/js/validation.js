const progressBar = document.querySelector(".progress-bar");

if (progressBar && !window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    const finalWidth = progressBar.style.width;
    progressBar.style.width = "0%";
    setTimeout(() => {
        progressBar.style.width = finalWidth;
    }, 300);
}
