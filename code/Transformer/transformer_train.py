import os
import torch
from torch.utils.data import Dataset, DataLoader
import torch.nn as nn
import torch.optim as optim
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score


device = torch.device('cuda:0' if torch.cuda.is_available() else 'cpu')

# Dataset definition
class PeptideDataset(Dataset):
    def __init__(self, embeddings, energies):
        self.embeddings = embeddings
        self.energies = energies

    def __len__(self):
        return len(self.embeddings)

    def __getitem__(self, idx):
        embedding = self.embeddings[idx]
        energy = self.energies[idx]
        return torch.tensor(embedding, dtype=torch.float32), torch.tensor(energy, dtype=torch.float32)

# Read the embeddings data from the CSV
data = pd.read_csv('ADCP_Results_embeddings.csv')

# Assuming the CSV contains columns for the 1280-dimensional embeddings (dim_1, dim_2, ..., dim_1280) and the energy label
# Extract embeddings and energies
embeddings = data.drop(columns=["sequence", "GB"]).values
energies = data["GB"].values

# Split data into training and testing sets
embeddings_train, embeddings_test, energies_train, energies_test, idx_train, idx_test = train_test_split(
    embeddings, energies, range(len(data)), test_size=0.2, random_state=42)

# Create dataset and dataloader for training data
train_dataset = PeptideDataset(embeddings_train, energies_train)
train_dataloader = DataLoader(train_dataset, batch_size=24, shuffle=True)

# Create dataset and dataloader for testing data
test_dataset = PeptideDataset(embeddings_test, energies_test)
test_dataloader = DataLoader(test_dataset, batch_size=24, shuffle=False)

# Define the model
class TransformerRegressor(nn.Module):
    def __init__(self, input_dim, d_model, nhead, num_encoder_layers, dropout=0.1):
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

# Hyperparameters
input_dim = 1280
d_model = 128
nhead = 8
num_encoder_layers = 3

# Create the model
model = TransformerRegressor(input_dim, d_model, nhead, num_encoder_layers).to(device)

class WeightedMSELoss(nn.Module):
    def __init__(self, mean, std, weight_factor=0.1):
        super(WeightedMSELoss, self).__init__()
        self.mean = mean
        self.std = std
        self.weight_factor = weight_factor

    def forward(self, inputs, targets):
        weights = torch.exp(self.weight_factor * torch.abs((targets - self.mean) / self.std)).to(device)
        return torch.mean(weights * (inputs - targets) ** 2)

# Calculate weights based on the distribution of energy values
energies_tensor = torch.tensor(energies_train)
mean_energy = energies_tensor.mean()
std_energy = energies_tensor.std()

criterion = WeightedMSELoss(mean_energy, std_energy).to(device)
optimizer = optim.Adam(model.parameters(), lr=0.0010, weight_decay=1e-5)

# Training loop
num_epochs = 250
best_r2 = -float('inf')
best_model_path = 'best_transformer_model.pth'

for epoch in range(num_epochs):
    model.train()
    total_loss = 0
    train_preds = []
    train_targets = []
    for batch in train_dataloader:
        embeddings, energies = batch
        embeddings, energies = embeddings.to(device), energies.to(device)
        optimizer.zero_grad()
        outputs = model(embeddings)
        loss = criterion(outputs.squeeze(), energies)
        loss.backward()
        optimizer.step()
        total_loss += loss.item()
        train_preds.extend(outputs.squeeze().tolist())
        train_targets.extend(energies.tolist())
    avg_loss = total_loss / len(train_dataloader)
    train_r2 = r2_score(train_targets, train_preds)
    print(f'Epoch[{epoch+1}/{num_epochs}], Loss: {avg_loss:.4f}, Train R2: {train_r2:.4f}')

    # Evaluate on the test set
    test_preds = []
    test_targets = []
    model.eval()
    with torch.no_grad():
        for batch in test_dataloader:
            embeddings, energies = batch
            embeddings, energies = embeddings.to(device), energies.to(device)
            outputs = model(embeddings)
            test_preds.extend(outputs.squeeze().tolist())
            test_targets.extend(energies.tolist())
    test_r2 = r2_score(test_targets, test_preds)
    print(f'Test R2: {test_r2:.4f}')

    # Save the model if it has the best R2 score
    if test_r2 > best_r2:
        best_r2 = test_r2
        torch.save(model.state_dict(), best_model_path)
        print(f'Best model saved with R2: {best_r2:.4f}')

# Load the best model
model.load_state_dict(torch.load(best_model_path))

# Make predictions on the test set using the best model
model.eval()
test_preds = []
test_targets = []

with torch.no_grad():
    for batch in test_dataloader:
        embeddings, energies = batch
        embeddings, energies = embeddings.to(device), energies.to(device)
        outputs = model(embeddings)
        test_preds.extend(outputs.squeeze().tolist())
        test_targets.extend(energies.tolist())

# Calculate MSE and R2 score for the best model
test_mse = mean_squared_error(test_targets, test_preds)
test_r2 = r2_score(test_targets, test_preds)

print(f'Best Model Test MSE: {test_mse:.4f}')
print(f'Best Model Test R2 score: {test_r2:.4f}')

predictions_df = pd.DataFrame({
    'sequence': data['sequence'].iloc[idx_test],
    'actual_energy': test_targets,
    'predicted_energy': test_preds
})
predictions_df.to_csv('test_predictions.csv', index=False)

print('Test predictions saved to test_predictions.csv')

