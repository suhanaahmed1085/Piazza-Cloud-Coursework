


TO RUN IN TERMINAL: 
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -r requirements-dev.txt

RUN THE APP: uvicorn piazza_app.main:app --reload
LINK TO THE APP: http://127.0.0.1:8000/docs

RUNNING THE TESTS: 
python -m pytest -v
    INDIVIDUALLY: 
python -m pytest tests/unit -v
python -m pytest tests/api -v