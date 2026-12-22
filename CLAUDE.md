# VEYRITH
Explainable fraud detection. Resume project, deadline 31 Dec 2026.

## Stack
Python, pandas, scikit-learn, XGBoost, SHAP, FastAPI, Streamlit

## Scope
No React, streaming, graph analysis or LLM features.

## Rules
- Features use only past transactions (no data leakage)
- Split train/validation/test by time
- Choose the threshold on validation data, not test
- Report PR-AUC, precision and recall, not just accuracy
- Never commit data files
- Explain your choices in simple language; I must defend them
- Update PROGRESS.md after each task
- Never run git commit or git push. I commit myself.
- Follow PLAN.md one task at a time. After each, show the output, suggest a commit message and wait.