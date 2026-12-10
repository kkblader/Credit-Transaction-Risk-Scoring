import pandas as pd
import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, roc_auc_score
from sklearn.preprocessing import LabelEncoder, OneHotEncoder, StandardScaler
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline

df = pd.read_csv(r'C:\p\projects\Credit  Transaction Risk Scoring\synthetic_fraud_dataset.csv')
x = df.drop(columns=['Transaction_ID','User_ID','Timestamp','Fraud_Label'])
y = df['Fraud_Label']

numerical_features = x.select_dtypes(include=["number"]).columns.tolist()
categorical_features = x.select_dtypes(exclude=["number"]).columns.tolist()

x_train, x_test, y_train, y_test = train_test_split(x,y, test_size=0.2, random_state=42, stratify=y)

preprocessor= ColumnTransformer(
    transformers=[
        ('num',StandardScaler(),numerical_features),
        ('cat',OneHotEncoder(drop='first', sparse_output=False, handle_unknown='ignore'),categorical_features)
    ]
)

pipeline = Pipeline([
    ('preprocessor', preprocessor),
    ('classifier', RandomForestClassifier(
        n_estimators=100, random_state=42,
        class_weight='balanced', max_depth=10))
])

pipeline.fit(x_train, y_train)
y_pred = pipeline.predict(x_test)

print(f"Accuracy score: {accuracy_score(y_test, y_pred)*100:.2f}")
print(f"roc_auc_score: {roc_auc_score(y_test, y_pred)*100:.2f}")
print("\nconfusion matrix: ")
print(confusion_matrix(y_test, y_pred))
print("\nclassification report: ")
print(classification_report(y_test, y_pred))

joblib.dump(pipeline, r"C:\p\projects\Credit  Transaction Risk Scoring\artifacts.joblib")
print("successfully saved complete pipleine artifact")