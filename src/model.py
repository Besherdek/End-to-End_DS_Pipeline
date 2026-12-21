import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import accuracy_score, classification_report
from sklearn.metrics import ConfusionMatrixDisplay
import matplotlib.pyplot as plt

df = pd.read_csv("../data/processed/clean.csv")

#drop rows that don't have all 4 nutrition facts
nutrition_columns = [
    "kcal",
    "Proteins",
    "Fats",
    "Carbohydrates"
]

df_knn = df.dropna(subset=nutrition_columns).copy()


#split data
X = df_knn[nutrition_columns]
y = df_knn["Category name"]

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=3
)


#knn (predicts category name based on nutritions)
knn = make_pipeline(
    StandardScaler(),
    KNeighborsClassifier(n_neighbors=1)
)

knn.fit(X_train, y_train)

y_pred = knn.predict(X_test)


#results k = 1 gives the highest score
print("Accuracy:", accuracy_score(y_test, y_pred))
print(classification_report(y_test, y_pred, zero_division=0))

ConfusionMatrixDisplay.from_predictions(
    y_test,
    y_pred,
    xticks_rotation="vertical"
)

plt.tight_layout()
plt.show()