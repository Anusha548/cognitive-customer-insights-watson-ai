# Run Cognitive Customer Insights

## V7 browser dashboard

Open the [live dashboard](https://anusha548.github.io/cognitive-customer-insights-watson-ai/) or open `docs/index.html` from a local checkout. Keep the entire `docs/` folder together. Both options support Company and Individual views without a Python server or IBM credentials.

To exercise the Company workflow, download **100 customers** and use **Import CSV**. The full dataset count should change from 1,000 to 100. Filter by **Higher** to see 8 profiles. Export CSV or PDF to save that selection. **Reset demo** restores the initial view. The downloaded results CSV has extra analysis fields. Use a sample CSV for an input template.

## Python app for individual reviews

The commands below run Flask and Streamlit. They do not start the static Company dashboard. Choose one launch method.

### Ubuntu or Windows with WSL

Use Python 3.12, venv and curl. From the project root in Ubuntu, use a Linux virtual environment even if you have a Windows environment.

```bash
python3.12 -m venv .venv_linux
source .venv_linux/bin/activate
python -m pip install -r lock-linux.txt
python -m pip check
bash start.sh
```

Open [Streamlit on port 8505](http://127.0.0.1:8505) and check [Flask readiness on port 5055](http://127.0.0.1:5055/ready). The launcher trains the models and runs the Python tests first. Keep the terminal open. Press Ctrl+C to stop it.

### Manual launch with two terminals

Clone the repository or extract its ZIP into a new folder. Open a terminal beside app.py. Use Python 3.12 and leave IBM environment settings empty for the first run. Dependency downloads require internet. The default application runs locally.

#### Windows PowerShell

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe train_models.py
.\.venv\Scripts\python.exe -m unittest -v
.\.venv\Scripts\python.exe app.py
```

In a second PowerShell window in the same folder run

```powershell
.\.venv\Scripts\python.exe -m streamlit run streamlit_app.py --server.address 127.0.0.1
```

#### Linux

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r lock-linux.txt
.venv/bin/python -m pip check
.venv/bin/python train_models.py
.venv/bin/python -m unittest -v
.venv/bin/python app.py
```

In a second terminal run `.venv/bin/python -m streamlit run streamlit_app.py --server.address 127.0.0.1`.

Open the local URL Streamlit prints. Visit http://127.0.0.1:5000/ready to check Flask. Stop both processes with Ctrl+C. Tests use a temporary port. If readiness fails, retrain locally in the same environment and restart Flask. Never load untrusted joblib files.

Training replaces data/customers_demo.csv, models/demo.joblib and evaluation.json. Older three-file bundles are incompatible. For slower machines set OMP_NUM_THREADS and OPENBLAS_NUM_THREADS to 1 before training, as in CI.

## Optional Watson sentiment

Use requirements-watson.txt instead of requirements.txt or lock-linux-watson.txt instead of lock-linux.txt in a fresh environment. Run the same training and tests. Tests simulate IBM responses. Copy .env.example to .env locally and set SENTIMENT_PROVIDER=watson and enter your own IBM_WATSON_NLU_API_KEY and IBM_WATSON_NLU_URL. Verify the example version with your service before use. Never commit credentials.

Restart Flask. Nonblank feedback now goes to IBM. Use an authorized service and fictional text. Confirm the provider, a valid label and numeric score. Configured failures return an error label. Setting SENTIMENT_PROVIDER=local and restarting restores local mode. No live IBM request was made during review.

Linux lock files pin transitive versions without hashes. Windows installs direct pins. The [Python workflow](.github/workflows/tests.yml) covers Ubuntu and Windows with and without the IBM SDK.

## Rebuild the browser data

After training in the pinned Linux environment, run `python export_browser.py` from the repository root. It checks the two browser assets without changing them. Load only a model you trained yourself. The script uses the fitted bundle and evaluation JSON for `docs/model.js`. It uses seed 5419 for the 1,000 profiles and seed 89 for independently assigned comments in `docs/demo.js`. The sample download buttons derive their rows from this file.

To intentionally regenerate both assets, run `python export_browser.py --write`. Review the diff and rerun browser checks. Different dependency versions or numeric libraries may change fitted parameters. Model or sample changes require reviewing the expected metrics before publishing. Training alone leaves the static dashboard unchanged.

## Browser checks

From the repository root, install Playwright in a separate environment. These commands use Bash on Linux or WSL.

```bash
python3.12 -m venv .venv_browser
.venv_browser/bin/python -m pip install playwright==1.62.0
.venv_browser/bin/python -m playwright install chromium
.venv_browser/bin/python check_browser.py
```

Set `CHROMIUM_PATH` to use an existing compatible browser executable. The test opens the local website, checks all three samples, reordered data, rejected duplicates, search, filters, pagination, individual scoring, CSV and PDF exports, and page width at 390 pixels. It uses temporary files. Add `--capture` to refresh the company screenshot and filtered PDF under `examples/` and the Individual and Model evaluation screenshots under `docs/`. All captures use the bundled demo.
