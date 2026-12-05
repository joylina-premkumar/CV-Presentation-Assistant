# CV Presentation Assistant

CV Presentation Assistant is a Flask app that collects CV details, scores completeness, gives suggestions for a target role, and generates a previewable, downloadable PDF. It supports Professional, Modern, Minimalist, and ATS-friendly layouts.

## Setup

Use Python 3.10 or newer. The setup and tests were verified on Linux with Python 3.12. Run the commands from the repository root.

### Windows PowerShell

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### macOS and Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Run and try the demo

```bash
python app.py
```

1. Open the address Flask prints, usually `http://127.0.0.1:5000/`, then select **Create My CV**.
2. Enter **Asha Kumar** and **asha@example.com** as sample data. Choose a PDF layout and target role, then select **Generate CV**. Name and email alone score **13/100**.
3. Check the PDF preview, select **Download PDF**, and open the downloaded file. Use **View CV analysis** to see the score, missing sections, and role suggestions. The screenshot shows the same sample after completing all scored sections.

| CV form | Analysis results |
| --- | --- |
| ![CV form showing synthetic contact details](docs/screenshots/cv-form.png) | ![Analysis showing a 100 out of 100 score for the fictional CV](docs/screenshots/cv-analysis.png) |

Debug mode defaults to off. For local debugging, set `FLASK_DEBUG=1`. The app generates a session signing key when `SECRET_KEY` is unset. A production deployment needs a strong, stable key supplied through the host's secret settings.

Under **View CV analysis**, the built-in summary checks flag blank or short summaries and common clichés. The feedback prompts you to describe your own work, tools, and results for the selected role. These checks need no account or API key.

Use **Draft from my CV details** under the summary field to get an editable starting point from details you've already entered. Drafting runs entirely in your browser and uses fixed wording around those details. Review the draft, then select **Use draft** to put it in the summary field.

### Browser console troubleshooting

If DevTools reports that a listener indicated an asynchronous response but the message channel closed, reload `/form` in a browser profile with extensions disabled. Chromium emits this message when an extension's messaging channel closes before its listener responds. If the message disappears, re-enable extensions one at a time to find the source. [Chromium extension messaging source](https://github.com/chromium/chromium/blob/main/extensions/browser/api/messaging/extension_message_port.cc)

## Optional AI feedback

### Local LLM demo with Ollama

1. Install [Ollama](https://ollama.com/download) on the computer running Flask. Start the Ollama application or run `ollama serve` in a separate terminal.
2. Run `ollama pull qwen2.5:1.5b` once to download the pretrained model. Subsequent inference is local and has no API fees.
3. Add `CV_AI_FEEDBACK=1` and `CV_AI_PROVIDER=ollama` to the project's local `.env` and restart Flask. Flask connects to Ollama on `127.0.0.1:11434`. Set `CV_OLLAMA_MODEL` if using a different model you've downloaded.
4. Enter `I am a dev` in **Professional Summary**, choose **Python Developer** as the target role, and select **AI feedback on your summary → Get feedback**. The model should ask for concrete examples or evidence, such as what you built or which tools you used.

The model receives the summary and target role. It returns coaching questions for you to review. The app checks the output format and leaves the CV text for you to edit. Model quality and response times depend on the model and computer. The built-in analysis, draft button, and PDF workflow work with AI feedback disabled or Ollama offline.

For a public deployment, the Flask host would need to run Ollama on the same machine and protect inference with access and request limits. Visitors' computers do not need to run Ollama.

### OpenAI option

Set `CV_AI_PROVIDER=openai` with `CV_AI_FEEDBACK=1` to use the existing OpenAI key-entry mode. Use an account you are authorized to use. This mode can incur API charges and requires outbound HTTPS access to `api.openai.com`. Use localhost or a trusted HTTPS deployment. The app uses the key for one request and clears the field when the request starts.

## Deploy a free demo on Render

Create a **Web Service** from the GitHub repository and select the **Python** runtime and **Free** instance type. Choose the branch containing the version you want to demo. Use `main` once the changes you want to show have been merged.

| Setting | Value |
| --- | --- |
| Build command | `python -m pip install -r requirements.txt gunicorn==27.0.1` |
| Start command | `gunicorn --no-control-socket --bind "0.0.0.0:$PORT" app:app` |
| Environment variable | `CV_AI_FEEDBACK=0` |
| Environment variable | `FLASK_DEBUG=0` |
| Secret environment variable | `SECRET_KEY`, a strong random value generated and stored in Render |

The hosted demo supports the CV form, built-in feedback, summary drafting, and PDF preview and download. Use synthetic CVs on the demo. Free Render instances can sleep, and files written to their local filesystem can disappear on a restart or redeploy. For live Qwen feedback, run the [local Ollama demo](#local-llm-demo-with-ollama).

Set **Auto-Deploy** to **On Commit** to rebuild and redeploy when a commit is pushed or merged into the branch connected to the service. Local edits and pushes to other branches do not update the site. If auto-deploy is off, select **Manual Deploy → Deploy latest commit** after the fix reaches the connected branch. The site URL stays the same after a successful redeploy. [Render deploy settings](https://render.com/docs/deploys#automatic-deploys)

## Run the tests

With the virtual environment active, run these commands from the repository root.

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q -ra
```

The suite covers form parsing and validation, score calculations, role suggestions, PDF contents and pagination, and Flask submission, preview, and download. It uses temporary output paths and needs no running Flask server or browser. To run only the PDF generation tests, use `python -m pytest tests/test_pdf.py -q`.

The full suite currently reports two expected failures. Phone input containing punctuation alone can pass validation, and the analyzer treats the personal section as present when all its fields are blank.

## Generate a PDF from Python

Pass the CV dictionary returned by `backend.cv_data.build_cv(form)` after checking its validation errors.

```python
from backend.pdf_generator import generate_cv_pdf

generate_cv_pdf(cv, template_name="professional", output_path="generated_cv.pdf")
```

Accepted layout IDs are `professional`, `modern`, `minimalist`, and `ats_friendly`.

## Limitations

- The score measures field completeness. A high score does not guarantee CV quality or an employer's ATS result.
- PDF preview depends on the browser's PDF viewer. The download link is available on the results page. Long email addresses can cause horizontal scrolling in the analysis card on narrow screens.
- The built-in PDF fonts have limited script coverage. Tamil and Chinese sample names were not preserved in testing.
- Each browser session can open its latest generated CV. Files remain in `instance/generated_pdfs/` until cleaned up. Keep generated files with real CV data out of Git.
- The Flask development server is for local use. Public deployment needs a production server behind HTTPS, submission limits, CSRF protection, and a policy for retaining CV data.

## Project layout

| Path | Purpose |
| --- | --- |
| `app.py` | Flask routes for the form, analysis results, preview, and download |
| `backend/` | CV data parsing, completeness analysis, and PDF generation |
| `cv_templates/` | Four ReportLab layouts |
| `templates/` and `static/` | HTML, styles, and browser scripts |
| `tests/` | Pytest tests for core logic, PDFs, and Flask routes |
| `requirements.txt` and `requirements-dev.txt` | Runtime and test dependencies |

## Team ownership

- **Advita:** CV input/data structure and the Flask application/routes.
- **Githesh:** CV analysis, suggestions and testing.
- **Joylina:** PDF generator, CV layouts, template selection, preview/download integration, integrating all modules and testing.
