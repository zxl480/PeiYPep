PeiYPep

Introduction
PeiYPep is a Python-based software package designed to predict the binding of hexapeptides to target proteins. The system utilizes a hybrid approach, leveraging both XGBoost and Transformer-based models to achieve high-accuracy predictions.

Required Software Environment
Ensure your environment meets the following version requirements for compatibility:
Python	3.10.19
torch	2.6.0 + cu118
torch-geometric	2.7.0
torchaudio	2.6.0 + cu118
torchvision	0.21.0 + cu118
pandas	2.3.3
NumPy	2.2.5
xgboost	1.6.2
fair-esm	2.0.0

Data Preprocessing Pipeline
The following scripts handle the cleaning and preparation of protein-peptide data sourced from the PepBDB database:
1.Cleaning: Run peptide_cleanup.py and receptor_cleanup.py to remove non-standard amino acids.
2.Structural Refinement: Run peptide_modelling.py to complete missing atoms and remove non-heavy atoms.
3.Fragmentation: Run peptide_split.py to divide peptide sequences into hexapeptides (6-mers).
4.Validation: Run peptide_validation.py to separate substrates from products, normalize stoichiometric coefficients, and remove common ions.
5.Sequence Extraction: Run peptide_receptor.py to extract peptide and protein sequences into JSON format.
6.Pocket Generation: Run pocket_create.py to define and generate the binding pocket.
7.Pocket Extraction: Run pocket.py to extract pocket-specific sequences into JSON format.
8.Data Merging: Run combined_peptide_receptor_pocket.py to merge peptide, receptor, and pocket data into a single JSON file.
9.Dataset Construction: Run data_all.py to generate negative samples via random mismatching and combine them with positive samples into data_all.json.

Models
XGBoost Classification Model
1.Training: Run xgboost_train.py to perform 5-fold cross-validation.
2.Inference: Run xgboost_predict_all.py to perform predictions on your dataset.

Transformer Regression Model
1.Feature Extraction (Train): Run prepare_esm1b_train.py to extract features using the ESM-1b model.
2.Training: Run transformer_train.py to train the regression model.
3.Feature Extraction (Predict): Run prepare_esm1b_predict.py for inference data feature preparation.
4.Inference: Run transformer_predict.py to execute final predictions.