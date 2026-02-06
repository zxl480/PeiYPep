import os
import pandas as pd
import numpy as np
import xgboost as xgb

# Function to load and preprocess training data (with labels)
def load_and_preprocess_training_data(file_path, target_column='Value'):
    df = pd.read_csv(file_path, low_memory=False)
    df = df.dropna()
    X = df.drop(columns=[target_column, 'name'])
    y = pd.to_numeric(df[target_column], errors='coerce').fillna(0).astype(int)
    return X, y

# Function to train the XGBoost model
def train_model(X_train, y_train, learning_rate=0.125, n_estimators=400, max_depth=20):
    model = xgb.XGBClassifier(
        use_label_encoder=False,
        eval_metric='logloss',
        n_estimators=n_estimators,
        learning_rate=learning_rate,
        max_depth=max_depth,
        min_child_weight=1,
        subsample=0.8,
        colsample_bytree=0.8,
        gamma=0,
        scale_pos_weight=1
    )
    model.fit(X_train, y_train)
    return model

# Function to make predictions
def predictions(model, X_test):
    y_pred_proba = model.predict_proba(X_test)[:, 1]
    y_pred = model.predict(X_test)
    return y_pred_proba, y_pred

# Function to process each peptide feature file in batches
def process_peptide_files(base_dir, model):
    for i in range(1, 64):
        peptide_dir = f'peptide_{i}'
        peptide_path = os.path.join(base_dir, peptide_dir)
        if os.path.isdir(peptide_path):
            output_data = []
            names = []
            
            for file in os.listdir(peptide_path):
                if file.startswith('peptides_feature_') and file.endswith('.csv'):
                    file_path = os.path.join(peptide_path, file)
                    print(f"Processing {file_path}...")
                    
                    # Load data in chunks
                    for chunk in pd.read_csv(file_path, chunksize=50000):
                        X_test = chunk.drop(columns=['name'])
                        
                        # Make predictions
                        y_pred_proba, y_pred = predictions(model, X_test)
                        
                        # Save results where probability > 0.8
                        selected_indices = np.where(y_pred_proba > 0.8)[0]
                        if selected_indices.size > 0:
                            selected_data = chunk.iloc[selected_indices]
                            output_data.append(selected_data)
                            names.extend(selected_data['name'].tolist())
                        print(selected_data['name'])
            # Save accumulated data to a single CSV file
            if output_data:
                combined_output = pd.concat(output_data, ignore_index=True)
                output_csv_path = os.path.join(peptide_path, f'peptides_positive_{i}.csv')
                combined_output.to_csv(output_csv_path, index=False)

                # Save names/sequences to a single TXT file
                output_txt_path = os.path.join(peptide_path, f'peptides_positive_{i}.txt')
                with open(output_txt_path, 'w') as f:
                    for name in names:
                        f.write(f"{name}\n")

# Main execution
def main():
    # Load and preprocess training data (with labels)
    X_train, y_train = load_and_preprocess_training_data('data_feature.csv')

    # Train the model
    model = train_model(X_train, y_train)

    # Process peptide files
    process_peptide_files('PepFeature', model)

# Run the main function
if __name__ == "__main__":
    main()

