from sklearn.datasets import load_diabetes, load_iris
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.metrics import accuracy_score, mean_absolute_error
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor

# Classification: predict the species of an iris flower.
iris = load_iris()
X_train, X_test, y_train, y_test = train_test_split(
    iris.data,
    iris.target,
    test_size=0.25,
    random_state=42,
    stratify=iris.target,
)

classification_models = {
    "Decision tree": DecisionTreeClassifier(random_state=42),
    "Random forest": RandomForestClassifier(
        n_estimators=100,
        max_features="sqrt",
        random_state=42,
    ),
}

print("CLASSIFICATION")
for name, model in classification_models.items():
    model.fit(X_train, y_train)
    predictions = model.predict(X_test)
    print(f"{name} accuracy: {accuracy_score(y_test, predictions):.1%}")

classifier = classification_models["Random forest"]
flower = X_test[:1]  # Keep one row in a 2D array.
predicted_class = classifier.predict(flower)[0]
print("Predicted species:", iris.target_names[predicted_class])
print("Class probabilities:", classifier.predict_proba(flower)[0].round(3))

# Regression: predict a numerical disease-progression score.
X, y = load_diabetes(return_X_y=True)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, random_state=42
)

regression_models = {
    "Decision tree": DecisionTreeRegressor(random_state=42),
    "Random forest": RandomForestRegressor(
        n_estimators=100,
        max_features=0.7,  # Consider 70% of the features at each split.
        random_state=42,
    ),
}

print("\nREGRESSION")
for name, model in regression_models.items():
    model.fit(X_train, y_train)
    predictions = model.predict(X_test)
    print(f"{name} MAE: {mean_absolute_error(y_test, predictions):.2f}")

regressor = regression_models["Random forest"]
patient = X_test[:1]
prediction = regressor.predict(patient)[0]
print(f"Predicted score: {prediction:.1f}")
print(f"Actual score:    {y_test[0]:.1f}")

# Verify that the forest prediction equals the average of its trees.
tree_predictions = [tree.predict(patient)[0] for tree in regressor.estimators_]
print(f"Average of the 100 trees: {sum(tree_predictions) / len(tree_predictions):.1f}")

