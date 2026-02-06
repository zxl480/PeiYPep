import json

# Load the two JSON files
with open('peptide_receptor.json', 'r') as f1:
    peptide_receptor_data = json.load(f1)

with open('pocket.json', 'r') as f2:
    pocket_final_data = json.load(f2)

# Create a dictionary for quick lookup of pocket data by name
pocket_data_dict = {entry['name']: entry for entry in pocket_final_data}

# Merge the two JSON objects
merged_data = []

for peptide_entry in peptide_receptor_data:
    name = peptide_entry['name']
    
    if name in pocket_data_dict:
        # Combine the peptide data and the corresponding pocket data
        combined_entry = {**peptide_entry, **pocket_data_dict[name]}
        merged_data.append(combined_entry)

# Save the merged data into a new JSON file
with open('combined_peptide_receptor_pocket.json', 'w') as outfile:
    json.dump(merged_data, outfile, indent=4)

print("Merged JSON data saved to 'merged_data.json'")

