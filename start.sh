#!/bin/bash
set -eu
cd "$(dirname "$0")"
export DEMO_PORT=5055 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1",5055)); t=socket.socket(); t.bind(("127.0.0.1",8505))'
python train_models.py
python -m unittest
python app.py &
pid=$!
trap 'kill "$pid" 2>/dev/null || true' EXIT
for attempt in {1..30}; do
  kill -0 "$pid"
  if curl -fs http://127.0.0.1:5055/ready; then
    python -m streamlit run streamlit_app.py --server.address 127.0.0.1 --server.port 8505 --server.headless true
    exit
  fi
  sleep 1
done
echo "API did not become ready."
exit 1
