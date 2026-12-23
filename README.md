# VEYRITH: Explainable Fraud Detection and Risk Intelligence

**Live demo:** https://veyrith.streamlit.app/

VEYRITH scores card transactions for fraud risk, shows what pushed each score up, and suggests an action.

## Screenshots

### Fraud Risk Dashboard
![Dashboard overview](screenshots/dashboard.png)

### Case Explanation: Why a Transaction Was Flagged
![Case view with reasons](screenshots/case.png)

### High-Risk Alerts by Category
![High-risk alerts by category](screenshots/chart.png)

## How it works

Transaction → behaviour features → XGBoost score → SHAP reasons → risk level and action → dashboard

- **Features:** amount, time, category, customer age, distance to merchant, and the card's past behaviour
- **Risk levels:** High (score ≥ 0.426), Medium (≥ 0.10), Low. The Medium cutoff is a manual choice.

## Results

Data: [Sparkov simulated card transactions](https://www.kaggle.com/datasets/kartik2112/fraud-detection).

Validation (latest 20% of the training file, used to choose the threshold):

| Model | PR-AUC | Precision | Recall |
|---|---|---|---|
| Logistic regression | 0.193 | 0.248 | 0.559 |
| XGBoost | 0.931 | 0.921 | 0.830 |

Final test (555,719 unseen transactions, 0.39% fraud):

| Model | PR-AUC | Precision | Recall |
|---|---|---|---|
| XGBoost | 0.900 | 0.867 | 0.800 |

## Preventing data leakage

- History features use only a card's earlier transactions.
- Data is split by time, not randomly.
- A test removes future rows and checks that earlier features do not change.

## Limitations

- The data is simulated, so real-world performance is unknown.
- SHAP reasons show what influenced the model, not the cause of fraud.
- The demo sample contains 5% fraud, far more than the full data.

## Run it

```bash
pip install -r requirements.txt
# put fraudTrain.csv and fraudTest.csv in data/
python3 feature_engineer.py
python3 train_baseline.py
python3 train_xgboost.py
python3 final_test.py
python3 make_demo.py
streamlit run app.py
```