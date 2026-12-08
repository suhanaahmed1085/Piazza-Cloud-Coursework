Add a short README.md in the main folder of your repository with:

A short description of Piazza and the main technologies used.
Prerequisites and commands to install dependencies.
Required configuration variables, using placeholders rather than real secrets, and the SQLite database location.
Commands to run the application locally and access its API documentation.
The command to run all tests with pytest.
Docker build/run instructions, the versioned Docker Hub image reference, and Kubernetes deployment and cleanup instructions. You may link to longer instructions elsewhere in your repository.
Clarification: The README explains how to run your project. Keep the analysis and screenshots in the report.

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