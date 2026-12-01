ONLINE SHOPPERS PURCHASING INTENTION

The executed notebook documents the full workflow and contains the training,
evaluation, plotting, and API verification code. The PowerPoint presents
the workflow and results. The artifacts folder contains the fitted pipeline,
evaluation figures, metrics, and an example request.

Setup and rerun

Use Python 3.15. Run these commands from this folder on macOS or Linux.

    python3.15 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt
    python -m nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=300 Online_Shoppers_Purchase_Intention.ipynb

You can also select the environment's Python kernel in your notebook editor
and run all cells. Keep the CSV and src directory beside the notebook.
Re-execution regenerates the model, figures, metrics, and API check results.

Streamlit demo

    python -m pip install -r streamlit_app/requirements.txt
    python -m streamlit run streamlit_app/app.py

Use the pre-filled session to reproduce an example from training or enter
the 16 fields for another completed session. The app and API share the
validation schema and read the same fitted pipeline and decision threshold.
The performance panel uses the held-out metrics in artifacts/results.json.

The Streamlit Community Cloud entry point on the online-shopping-streamlit
branch is MachineLearning/online-shopping-classification/streamlit_app/app.py.
Select Python 3.15 when creating the app.

Local API and client integration

    python -m uvicorn src.app:app --host 127.0.0.1 --port 8000

Open http://127.0.0.1:8000/docs for the schema and an interactive request
form. In a separate terminal, from this folder, run:

    curl --fail-with-body http://127.0.0.1:8000/health
    curl --fail-with-body -H 'Content-Type: application/json' \
      --data @artifacts/sample_session.json http://127.0.0.1:8000/predict

Send the 16 fields shown in that example. The page counts and durations
must be nonnegative. Use the same duration units, rate definitions and
nominal code mappings as the source dataset. Rates are fractions in [0, 1].
Send Weekend as a JSON Boolean. The schema expects Month abbreviations as
shown in /docs, with June spelled out. Revenue and PageValues are omitted
from the request. The output includes purchase_score, purchase_flag,
threshold, model, and model_version. A higher score ranks a session higher.
Use the returned flag if you want the validation-selected F1 operating
point. The score has not been calibrated as a probability.

The service produces structured request logs for latency, status, input
fields outside the development ranges, unseen category fields, and
prediction flags. See the monitoring section of the notebook for how to
join predictions to delayed purchase outcomes, track performance, and
use feedback. No personal identifiers are required by the demo API.

Evaluation scope

The holdout contains completed sessions from the source site. It does not
estimate the effect of targeting shoppers or performance on early-session,
future-period, or other-shop data. PageValues was excluded because the
CSV cannot verify when the transaction-derived statistic was available.

Dataset credit

Sakar, C. and Kastro, Y. (2018). Online Shoppers Purchasing Intention
Dataset. UCI Machine Learning Repository. CC BY 4.0.
https://doi.org/10.24432/C5F88Q
https://archive.ics.uci.edu/dataset/468/online
