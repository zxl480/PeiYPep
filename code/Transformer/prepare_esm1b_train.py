import torch
import esm
import pandas as pd

data = pd.read_csv("ADCP_Results.csv")

# Load the pre-trained ESM1b model and alphabet
model, alphabet = esm.pretrained.esm1b_t33_650M_UR50S()
model = model.eval().to('cuda:0')
batch_converter = alphabet.get_batch_converter()

# Function to generate embedding vectors
def get_embedding(sequence):
    batch_labels, batch_strs, batch_tokens = batch_converter([("seq", sequence)])
    batch_tokens = batch_tokens.to('cuda:0')

    with torch.no_grad():
        results = model(batch_tokens, repr_layers=[33], return_contacts=False)
    token_representations = results["representations"][33].squeeze(0)

    sequence_embedding = token_representations.mean(dim=0)
    return sequence_embedding.cpu().numpy() 
results = []

# Process each sequence and save its vector and energy
for index, row in data.iterrows():
    sequence = row["sequence"]
    gb_value = row["GB"]

    embedding_vector = get_embedding(sequence)

    results.append([sequence, gb_value] + embedding_vector.tolist())

embedding_df = pd.DataFrame(results, columns=["sequence", "GB"] + [f"dim_{i+1}" for i in range(1280)])
embedding_df.to_csv("ADCP_Results_embeddings.csv", index=False)

