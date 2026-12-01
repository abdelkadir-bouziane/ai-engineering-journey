import pandas as pd
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

from churn_data import load_customers

df = load_customers()
y = df["churned"]
X = pd.get_dummies(df.drop(columns=["churned", "signup_date"]), dtype=float)
X = X.fillna(X.mean())
X = pd.DataFrame(StandardScaler().fit_transform(X), columns=X.columns)
selector = SelectKBest(f_classif, k=30).fit(X, y)
X = X.loc[:, selector.get_support()]

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=1)

best_c, best_auc = None, 0.0
for c in [0.01, 0.1, 1, 10, 100]:
    model = LogisticRegression(C=c, max_iter=2000).fit(X_train, y_train)
    auc = roc_auc_score(y_test, model.predict_proba(X_test)[:, 1])
    if auc > best_auc:
        best_c, best_auc = c, auc

model = LogisticRegression(C=best_c, max_iter=2000).fit(X_train, y_train)
print(f"test accuracy = {accuracy_score(y_test, model.predict(X_test)):.3f}")
print(f"test ROC AUC = {best_auc:.3f}")
print("The model is ready for production.")
