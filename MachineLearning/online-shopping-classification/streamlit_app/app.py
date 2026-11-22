"""Score completed shopping sessions with the classifier exported by the notebook."""

import json
import sys
from pathlib import Path

import joblib
import pandas as pd
import streamlit as st
from pydantic import ValidationError

PROJECT_DIR = Path(__file__).resolve().parents[1]
ARTIFACTS = PROJECT_DIR / "artifacts"
project_path = str(PROJECT_DIR)
if project_path not in sys.path:
    sys.path.insert(0, project_path)

from src.features import MONTHS, VISITOR_TYPES
from src.session import Session


@st.cache_resource
def load_model():
    return joblib.load(ARTIFACTS / "model.joblib")


bundle = load_model()
report = json.loads((ARTIFACTS / "results.json").read_text(encoding="utf-8"))
sample = json.loads((ARTIFACTS / "sample_session.json").read_text(encoding="utf-8"))

st.set_page_config(page_title=f"Shopping Intent | {bundle['model']}")
st.title("Online Shopping Intent")
st.write("Score a completed shopping session. The form starts with an example from the training data.")

activity = (
    ("Administrative", "Administrative"),
    ("Informational", "Informational"),
    ("ProductRelated", "Product"),
)
rates = (
    ("BounceRates", "Bounce rate"),
    ("ExitRates", "Exit rate"),
    ("SpecialDay", "Special day proximity"),
)
codes = (
    ("OperatingSystems", "Operating system code"),
    ("Browser", "Browser code"),
    ("Region", "Region code"),
    ("TrafficType", "Traffic source code"),
)

values = {}
with st.form("session"):
    activity_column, context_column = st.columns(2)
    with activity_column:
        st.subheader("Page activity")
        for field, label in activity:
            count_col, duration_col = st.columns(2)
            duration = f"{field}_Duration"
            values[field] = count_col.number_input(
                f"{label} pages", min_value=0, value=sample[field]
            )
            values[duration] = duration_col.number_input(
                f"{label} time", min_value=0.0, value=float(sample[duration]),
                help="Use the same duration units as the source data.",
            )
        for field, label in rates:
            values[field] = st.number_input(
                label, min_value=0.0, max_value=1.0, value=float(sample[field]),
                format="%.6f", step=0.01,
            )

    with context_column:
        st.subheader("Session context")
        values["Month"] = st.selectbox("Month", MONTHS, index=MONTHS.index(sample["Month"]))
        values["VisitorType"] = st.selectbox(
            "Visitor type", VISITOR_TYPES, index=VISITOR_TYPES.index(sample["VisitorType"]),
            format_func=lambda label: label.replace("_", " "),
        )
        values["Weekend"] = st.checkbox("Weekend", value=sample["Weekend"])
        for field, label in codes:
            values[field] = st.number_input(
                label, min_value=1, value=sample[field],
                help="Use the same category mapping as the source data.",
            )

    submitted = st.form_submit_button("Score session", type="primary")

if submitted:
    try:
        session = Session.model_validate(values)
    except ValidationError as error:
        for issue in error.errors():
            st.error(issue["msg"].removeprefix("Value error, "))
    else:
        record = session.model_dump()
        out_of_range = [
            field for field, (low, high) in bundle["ranges"].items()
            if not low <= record[field] <= high
        ]
        unseen_categories = [
            field for field, seen in bundle["categories"].items() if record[field] not in seen
        ]
        if out_of_range:
            st.warning("Outside the model's fitting ranges: " + ", ".join(out_of_range))
        if unseen_categories:
            st.warning("Category values absent from fitting data: " + ", ".join(unseen_categories))

        frame = pd.DataFrame([record], columns=bundle["features"])
        score = float(bundle["pipeline"].predict_proba(frame)[0, 1])
        threshold = bundle["threshold"]
        score_col, decision_col = st.columns(2)
        score_col.metric("Purchase intent score", f"{score:.3f}")
        decision_col.metric("Decision", "Flagged" if score >= threshold else "Below threshold")
        st.caption(f"Validation threshold {threshold:.3f}. Use the score for ranking. Probability calibration was not evaluated.")

with st.expander("Model performance"):
    metrics = report["test"]
    st.write(f"{bundle['model']} · {report['splits']['Test']['rows']:,} held-out sessions")
    ap_col, f1_col, recall_col = st.columns(3)
    ap_col.metric("Average precision", f"{metrics['AP']:.3f}")
    f1_col.metric("F1", f"{metrics['F1']:.3f}")
    recall_col.metric("Purchase recall", f"{metrics['Recall']:.1%}")
    st.caption("Evaluation used completed sessions from one shop. See the UCI dataset for details.")
    st.link_button("Dataset and attribution", "https://doi.org/10.24432/C5F88Q")
