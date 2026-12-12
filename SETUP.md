# Local setup

Clone the repository or extract its ZIP into a new folder. Open a terminal beside app.py. Use Python 3.12 and leave IBM environment settings empty for the first run. Dependency downloads require internet. The default application runs locally.

## Windows PowerShell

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

## Linux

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

Linux freezes include transitive versions without hashes. Windows uses direct pins and was not run locally. The included workflow is configured for both platforms and both dependency modes.

## Side-by-side Ubuntu launch

With the Linux environment active in this folder, run `bash start.sh` to retrain, run twelve tests and serve on API port 5055 and UI port 8505. Keep the terminal open. Ctrl+C stops the demo.
