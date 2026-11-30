
document.addEventListener("DOMContentLoaded", function () {

    // 1. Display a message when the page is loaded
    console.log("CV Analyzer Dashboard Loaded Successfully!");

    // 2. Highlight result cards when clicked
    const resultCards = document.querySelectorAll(".result-card");

    resultCards.forEach(function (card) {

        card.addEventListener("click", function () {

            card.classList.toggle("active-card");

        });

    });

    // 3. Animate the CV score progress bar
    const progressBar = document.querySelector(".progress-bar");

    if (progressBar) {

        const finalWidth = progressBar.style.width;

        progressBar.style.width = "0%";

        setTimeout(function () {

            progressBar.style.width = finalWidth;

        }, 300);

    }

    // 4. Add a message when no recommendations are available
    const recommendationSections = document.querySelectorAll(".result-card");

    recommendationSections.forEach(function (section) {

        if (section.textContent.trim() === "") {

            section.style.display = "none";

        }

    });

});
