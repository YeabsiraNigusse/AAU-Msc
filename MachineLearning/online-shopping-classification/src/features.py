"""Shared raw input schema and deterministic session features."""

import numpy as np
from sklearn.preprocessing import FunctionTransformer

COUNTS = ["Administrative", "Informational", "ProductRelated"]
DURATIONS = [f"{field}_Duration" for field in COUNTS]
RATES = ["BounceRates", "ExitRates", "SpecialDay"]
NUMERIC = COUNTS + DURATIONS + RATES
CATEGORY_CODES = ["OperatingSystems", "Browser", "Region", "TrafficType"]
CATEGORY = ["Month", *CATEGORY_CODES, "VisitorType", "Weekend"]
FEATURES = NUMERIC + CATEGORY
ENGINEERED = ["TotalPages", "TotalDuration", "ProductPageShare"]
MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "June", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
VISITOR_TYPES = ("New_Visitor", "Returning_Visitor", "Other")


def session_features(frame):
    """Aggregate activity and put all nominal codes on a common string representation."""
    result = frame[FEATURES].copy()
    result["TotalPages"] = result[COUNTS].sum(axis=1, min_count=len(COUNTS))
    result["TotalDuration"] = result[DURATIONS].sum(axis=1, min_count=len(DURATIONS))
    total = result["TotalPages"]
    result["ProductPageShare"] = result["ProductRelated"].div(total.where(total.ne(0))).mask(total.eq(0), 0)
    for column in CATEGORY:
        values = result[column]
        if column in CATEGORY_CODES:
            values = values.astype("Int64")
        values = values.astype("string")
        result[column] = values.astype(object).where(values.notna(), np.nan)
    return result


def feature_transformer():
    return FunctionTransformer(session_features)
