import os
import torch
import pandas as pd
from torch.utils.data import Dataset, DataLoader
import torch.nn as nn

# Define the PeptideDataset class
class PeptideDataset(Dataset):
    def __init__(self, embeddings):
        self.embeddings = embeddings

    def __len__(self):
        return len(self.embeddings)

    def __getitem__(self, idx):
        embedding = self.embeddings[idx]
        return torch.tensor(embedding, dtype=torch.float32)

# Define the TransformerRegressor class
class TransformerRegressor(nn.Module):
    def __init__(self, input_dim, d_model, nhead, num_encoder_layers, dropout=0.4):
        super(TransformerRegressor, self).__init__()
        self.embedding = nn.Linear(input_dim, d_model)
        self.transformer_encoder = nn.TransformerEncoder(
            nn.TransformerEncoderLayer(d_model, nhead, dropout=dropout),
            num_encoder_layers
        )
        self.fc = nn.Linear(d_model, 1)

    def forward(self, src):
        embedded = self.embedding(src).unsqueeze(1)
        transformer_output = self.transformer_encoder(embedded.permute(1, 0, 2))
        output = self.fc(transformer_output[0, :, :])
        return output

# Load the data (embeddings)
data = pd.read_csv("combined_peptides_positive_embeddings.csv")
embeddings = data.drop(columns=["sequence"]).values

# Load the trained model
device = torch.device('cuda:0' if torch.cuda.is_available() else 'cpu')
input_dim = embeddings.shape[1]
d_model = 128
nhead = 8
num_encoder_layers = 3

model = TransformerRegressor(input_dim, d_model, nhead, num_encoder_layers).to(device)
model.load_state_dict(torch.load('best_transformer_model.pth'))
model.eval()

# Create DataLoader for the embeddings
pred_dataset = PeptideDataset(embeddings)
pred_dataloader = DataLoader(pred_dataset, batch_size=48, shuffle=False)

# Make predictions
predicted_kcat_values = []
original_sequences = []

with torch.no_grad():
    for batch in pred_dataloader:
        embeddings_batch = batch.to(device)
        outputs = model(embeddings_batch)
        predicted_kcat_values.extend(outputs.squeeze().cpu().tolist())

# Create a DataFrame with sequences and predicted kcat values
results_df = pd.DataFrame({
    'sequence': data['sequence'],
    'predicted_kcat': predicted_kcat_values
})


results_df = results_df.sort_values(by='predicted_kcat', ascending=False)
results_df.to_csv('predicted_kcat_values.csv', index=False)
print('Predicted kcat values saved to predicted_kcat_values.csv')



