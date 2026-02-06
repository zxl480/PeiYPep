import os
import pandas as pd
import xgboost as xgb
from sklearn.model_selection import GridSearchCV, StratifiedGroupKFold
from sklearn.metrics import make_scorer, precision_score, recall_score, f1_score, roc_auc_score
import warnings
warnings.filterwarnings("ignore")

os.environ["CUDA_VISIBLE_DEVICES"] = "0"

# Step 1: Read and preprocess data
df = pd.read_csv("data_feature.csv", low_memory=False)

df['Base_Name'] = df['name'].str.split('_').str[:2].str.join('_')
X = df.drop(columns=['Value', 'name', 'Base_Name'])
y = pd.to_numeric(df['Value'], errors='coerce').fillna(0).astype(int)
groups = df['Base_Name']

# Step 2: Define model and hyperparameter search space (using GPU)
model = xgb.XGBClassifier(
    tree_method='hist',
    device='cuda',
    max_bin=64,
    use_label_encoder=False,
    eval_metric='logloss',
)

param_grid = {
    'learning_rate': [0.1, 0.125, 0.15, 0.175, 0.2],
    'n_estimators': [200, 250, 300, 350, 400],
    'max_depth': [10, 12, 14, 15, 16, 18, 20]
}

# Step 3: Multi-metric scoring
scoring = {
    'precision': make_scorer(precision_score),
    'recall': make_scorer(recall_score),
    'f1': make_scorer(f1_score),
    'roc_auc': make_scorer(roc_auc_score, needs_proba=True)
}

# Step 4: Configure GridSearchCV, limit n_jobs=1 to avoid multi-threaded GPU memory competition
cv = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)

grid = GridSearchCV(
    estimator=model,
    param_grid=param_grid,
    scoring=scoring,
    refit='precision',
    cv=cv,
    return_train_score=False,
    verbose=2,
    n_jobs=1
)

# Step 5: Model fitting
grid.fit(X, y, groups=groups)

# Step 6: Save results to CSV
results_df = pd.DataFrame(grid.cv_results_)
cols_to_save = [
    'params',
    'mean_test_precision',
    'mean_test_recall',
    'mean_test_f1',
    'mean_test_roc_auc'
]
results_df[cols_to_save].to_csv("grid_search_results.csv", index=False)

# Step 7: Print best model information
print("Best hyperparameter combination:", grid.best_params_)
print("Corresponding average 5-fold Precision score:", grid.best_score_)