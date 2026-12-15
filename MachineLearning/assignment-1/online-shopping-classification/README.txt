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

How to read the classification results
======================================

A purchase is the positive class. About 16% of sessions ended in a purchase.
We used validation average precision (AP) to choose the model and validation
F1 to choose the score at which to flag a session as a likely purchase.

Model comparison on 2,441 validation sessions at a threshold of 0.50

Model                         Accuracy Precision  Recall     F1 ROC-AUC     AP
Class prior                      84.4%      0.0%    0.0%  0.000   0.500  0.156
Logistic regression              84.2%     43.3%    3.4%  0.063   0.744  0.317
Random Forest                    84.6%     54.7%    9.2%  0.157   0.776  0.382
Logistic regression (tuned)      84.2%     30.8%    1.0%  0.020   0.746  0.322
Random Forest (tuned)            80.1%     39.3%   50.4%  0.442   0.790  0.403

The class-prior baseline uses DummyClassifier(strategy="prior"). It assigns
every session the training purchase rate, about 0.156. At 0.50 it flags
nothing, so it gets 84.4% accuracy while missing all 381 purchases.

Logistic regression combines weighted features into a linear score and
applies the sigmoid function. Before tuning, 43.3% of its flags were correct,
but it found only 3.4% of purchases. Tuning improved AP slightly while
reducing recall at 0.50. A better ranking can still produce fewer flags.

Random Forest averages predictions from decision trees that can learn
interactions, such as how browsing time and exit rate work together.
The original forest found 9.2% of purchases. Tuning raised recall to 50.4%
at the cost of more false alarms. The tuned forest had the highest validation
AP (0.403), though its much higher training AP (0.999) suggests overfitting.

Choosing the threshold

Lowering the tuned forest's cutoff from 0.50 to 0.423 raised validation
recall from 50.4% to 66.7% and reduced precision from 39.3% to 35.3%.
This cutoff maximized validation F1, raising it from 0.442 to 0.461.
Changing the cutoff leaves the score ranking, ROC-AUC and AP unchanged.

Final results on 2,441 held-out test sessions

We refit the selected forest on training and validation data and kept the
chosen cutoff. Only the selected model and baseline were tested.

Model                         Accuracy Precision  Recall     F1 ROC-AUC     AP
Class prior                      84.4%      0.0%    0.0%  0.000   0.500  0.156
Random Forest                    74.0%     32.9%   63.4%  0.433   0.787  0.372

The forest's confusion matrix shows what each decision meant.

                          Flagged purchase    No flag
Actual purchase              242 (TP)         140 (FN)
Actual non-purchase          494 (FP)       1,565 (TN)

TP and TN are correct positive and negative predictions. FP counts false
alarms and FN counts missed purchases.

What each metric measures

Accuracy = (TP + TN) / all sessions
    The forest classified 1,807 of 2,441 sessions correctly (74.0%).
    The baseline scored higher because non-purchases were so common.

Precision = TP / (TP + FP)
    Of 736 flagged sessions, 242 ended in a purchase (32.9%). Precision
    matters when each false alarm costs money. With no flags, baseline
    precision is undefined and the evaluation reports zero.

Recall = TP / (TP + FN)
    Of 382 actual purchases, the forest found 242 (63.4%). Recall matters
    when missing buyers is costly. Precision and recall count the same
    correct flags but divide by different totals.

F1 = 2 * precision * recall / (precision + recall)
    This harmonic mean rewards a balance between precision and recall.
    The forest's F1 of 0.433 reflects its lower precision despite finding
    most purchases. The baseline found no purchases and scored zero.

ROC-AUC = area under the receiver operating characteristic curve
    This curve plots recall against the false positive rate, FP / (FP + TN),
    across cutoffs. The forest ranked a random purchase above a random
    non-purchase about 78.7% of the time, counting ties as half credit.
    The baseline ties every pair and scores 0.500.

Average precision (AP) = sum of precision times each increase in recall
    As the cutoff falls, AP rewards finding buyers while precision is high.
    It focuses on the rare purchase class, which is why we used it to select
    the model. Test AP was 0.372, about 2.4 times the baseline of 0.156.

All figures come from artifacts/results.json and are rounded for display.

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
