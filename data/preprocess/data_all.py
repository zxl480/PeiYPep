import json
import random

# Step 1: Read the JSON file
#with open('combined_peptide_receptor_pocket.json', 'r') as f:
 #   data = json.load(f)

with open('combined_peptide_receptor_pocket.json','r') as f:
     data = json.load(f)
# Step 2: Extract all original peptides and create a set of original peptide-pocket combinations
original_peptides = [entry["peptide"] for entry in data]
original_combinations = set((entry["peptide"], entry["pocket"]) for entry in data)

# Step 3: Shuffle the peptides randomly
shuffled_peptides = original_peptides[:]
random.shuffle(shuffled_peptides)

shuffled_data = []

# Step 4: Create new entries with shuffled peptides
for i, entry in enumerate(data):
    # Assign a shuffled peptide to the current entry
    new_peptide = shuffled_peptides[i]
    print(entry["peptide"])   
    # Ensure the new combination of peptide and pocket is unique
    while (new_peptide, entry["pocket"]) in original_combinations:
        random.shuffle(shuffled_peptides)
        new_peptide = shuffled_peptides[i]

    # Create a new entry with the shuffled peptide and value set to 0
    new_entry = {
        "name": entry["name"],
        "peptide": new_peptide,
        "receptor": entry["receptor"],
        "Value": 0,
        "pocket": entry["pocket"]
    }
    
    shuffled_data.append(new_entry)

# Step 5: Combine original and shuffled data
combined_data = data + shuffled_data
random.shuffle(combined_data)
# Step 6: Save the new data to a JSON file
with open('data_all.json', 'w') as f:
    json.dump(combined_data, f, indent=4)

print("New shuffled data saved to shuffled_data.json")

