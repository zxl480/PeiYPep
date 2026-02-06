import torch
import esm
import pandas as pd

# Load the data
data = pd.read_csv("combined_peptides_positive.txt", header=None, names=["sequence"])

# Load the pre-trained ESM1b model and alphabet
model, alphabet = esm.pretrained.esm1b_t33_650M_UR50S()
model = model.eval().to('cuda:0')  # Use GPU cuda:0 if available
batch_converter = alphabet.get_batch_converter()

# Function to generate embedding vectors
def get_embedding(sequence):
    # Convert to batch format expected by the model
    batch_labels, batch_strs, batch_tokens = batch_converter([("seq", sequence)])
    batch_tokens = batch_tokens.to('cuda:0')

    with torch.no_grad():
        results = model(batch_tokens, repr_layers=[33], return_contacts=False)
    token_representations = results["representations"][33].squeeze(0)

    # Average all token embeddings to get a single 1280-dimensional vector for the sequence
    sequence_embedding = token_representations.mean(dim=0)
    return sequence_embedding.cpu().numpy()  # Move to CPU for saving to CSV

# Create a list to store vectors and energies
results = []

# Process each sequence and save its vector and energy
for index, row in data.iterrows():
    sequence = row["sequence"]

    # Get the embedding vector
    embedding_vector = get_embedding(sequence)

    # Append the result (sequence vector) as a row in the results list
    results.append([sequence] + embedding_vector.tolist())

# Convert results to a DataFrame and save as CSV
embedding_df = pd.DataFrame(results, columns=["sequence"] + [f"dim_{i+1}" for i in range(1280)])
embedding_df.to_csv("combined_peptides_positive_embeddings.csv", index=False)