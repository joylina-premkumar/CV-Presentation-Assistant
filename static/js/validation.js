const progressBar = document.querySelector(".progress-bar");

if (progressBar && !window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    const finalWidth = progressBar.style.width;
    progressBar.style.width = "0%";
    setTimeout(() => {
        progressBar.style.width = finalWidth;
    }, 300);
}

function buildSummaryDraft(form) {
    const data = new FormData(form);
    const values = field => data.getAll(field).map(value => value.trim().replace(/\s+/g, " "));
    const firstValue = field => values(field).find(Boolean);

    // Keep the two fields tied to the same repeatable row.
    function firstCompletePair(firstField, secondField) {
        const secondValues = values(secondField);
        const firstValues = values(firstField);
        const index = firstValues.findIndex((value, row) => value && secondValues[row]);
        return index === -1 ? [] : [firstValues[index], secondValues[index]];
    }

    const [job, company] = firstCompletePair("experience_role", "experience_company");
    const [degree, institution] = firstCompletePair("education_degree", "education_institution");
    const project = firstValue("project_title");
    const achievement = firstValue("achievement_title");
    const skills = [...new Set(values("skills").filter(Boolean))].slice(0, 4);
    const lines = [];

    if (job) {
        lines.push(`My experience includes the role of ${job} at ${company}`);
    } else if (degree) {
        lines.push(`My education includes ${degree} at ${institution}`);
    }
    if (project) {
        lines.push(`My projects include ${project}`);
    } else if (achievement) {
        lines.push(`My achievements include ${achievement}`);
    }
    if (skills.length) {
        const skillList = new Intl.ListFormat("en", { type: "conjunction" });
        lines.push(`My skills include ${skillList.format(skills)}`);
    }
    return lines.map(line => /[.!?]$/.test(line) ? line : `${line}.`).join(" ");
}

const summaryDraft = document.querySelector("[data-summary-draft]");

if (summaryDraft) {
    const form = summaryDraft.closest("form");
    const summary = form.elements.namedItem("summary");
    const preview = summaryDraft.querySelector("[data-draft-result]");
    const useDraft = summaryDraft.querySelector("[data-use-draft]");
    let draft = "";
    summaryDraft.hidden = false;

    function showDraft(text, note = "") {
        draft = text;
        preview.textContent = text
            ? note + text
            : "Add a skill, project, achievement, or an education or experience entry to draft a summary.";
        useDraft.hidden = !text;
    }

    summaryDraft.querySelector("[data-build-draft]").addEventListener("click", () => {
        showDraft(buildSummaryDraft(form));
    });

    useDraft.addEventListener("click", () => {
        const updatedDraft = buildSummaryDraft(form);
        if (updatedDraft !== draft) {
            showDraft(updatedDraft, "Your CV details changed. Review the new draft. ");
            return;
        }
        summary.value = draft;
        preview.textContent = "Draft applied. Review and edit the summary before generating your CV.";
        useDraft.hidden = true;
        summary.focus();
    });
}

const summaryFeedback = document.querySelector("[data-summary-feedback]");

if (summaryFeedback && window.isSecureContext) {
    const form = summaryFeedback.closest("form");
    const summary = form.elements.namedItem("summary");
    const role = form.elements.namedItem("target_role");
    const key = summaryFeedback.querySelector("[data-feedback-key]");
    const button = summaryFeedback.querySelector("[data-feedback-button]");
    const result = summaryFeedback.querySelector("[data-feedback-result]");
    const limit = Number(summaryFeedback.dataset.summaryLimit);
    summaryFeedback.hidden = false;

    key?.addEventListener("keydown", event => {
        if (event.key === "Enter") {
            event.preventDefault();
            button.click();
        }
    });

    button.addEventListener("click", async () => {
        const text = summary.value.trim();
        const length = Array.from(text).length;

        if (!length || length > limit) {
            result.textContent = `Enter a summary of 1 to ${limit} characters.`;
            summary.focus();
            return;
        }
        const headers = { "Content-Type": "application/json" };
        if (key) {
            const apiKey = key.value.trim();
            if (!apiKey) {
                result.textContent = "Enter your OpenAI API key.";
                key.focus();
                return;
            }
            headers.Authorization = `Bearer ${apiKey}`;
            key.value = "";
        }

        button.disabled = true;
        result.textContent = "Getting AI feedback…";

        try {
            const response = await fetch(summaryFeedback.dataset.summaryFeedback, {
                method: "POST",
                credentials: "omit",
                redirect: "error",
                headers,
                body: JSON.stringify({ summary: text, target_role: role.value }),
                signal: AbortSignal.timeout(key ? 15000 : 55000),
            });
            const data = await response.json();
            result.textContent = response.ok ? data.feedback : data.error;
        } catch {
            result.textContent = "AI feedback is unavailable. You can still generate your CV.";
        } finally {
            button.disabled = false;
        }
    });
}
