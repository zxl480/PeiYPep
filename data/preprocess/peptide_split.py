import os
import shutil

# Step 1: Read the subdirectory names from the .txt file
with open('peptide_cleanup.txt', 'r') as file:
    subdirectories = file.read().splitlines()

# Initialize a list to store subdirectories with missing files
missing_files_dirs = []

# Initialize a list to store new subdirectory names under peptide_full
new_subdir_list = []

# Function to get the full residue identifier
def get_residue_identifier(line):
    return line[22:27].strip()  # Residue name + Chain ID + Residue Number + Insertion Code

# Step 2: Process each subdirectory
for subdir in subdirectories:
    subdir_path = os.path.join('../pepbdb_clean', subdir)

    # Step 3: Check if peptide_final.pdb and receptor_final.pdb exist
    peptide_pdb_path = os.path.join(subdir_path, 'peptide_final.pdb')
    receptor_pdb_path = os.path.join(subdir_path, 'receptor_final.pdb')

    if not os.path.exists(peptide_pdb_path) or not os.path.exists(receptor_pdb_path):
        missing_files_dirs.append(subdir)
        continue

    # Step 4: Read the peptide_final.pdb file
    with open(peptide_pdb_path, 'r') as pdb_file:
        pdb_lines = pdb_file.readlines()

    # Step 5: Extract the unique residue identifiers in the order of appearance
    residues = []
    for line in pdb_lines:
        if line.startswith("ATOM"):
            residue_identifier = get_residue_identifier(line)
            if residue_identifier not in residues:
                residues.append(residue_identifier)
    num_residues = len(residues)

    # Skip the subdirectory if there are fewer than 6 residues
    if num_residues < 6:
        continue

    # Step 6: Split the peptide into fragments of 6 residues based on appearance order
    for i in range(num_residues - 5):
        # Extract the residues for the current fragment
        fragment_residues = residues[i:i + 6]

        # Step 7: Extract lines corresponding to the current fragment
        split_pdb_lines = []
        for line in pdb_lines:
            if line.startswith("ATOM"):
                residue_identifier = get_residue_identifier(line)
                if residue_identifier in fragment_residues:
                    split_pdb_lines.append(line)

        # Only save the fragment if it has exactly 6 residues
        if len(fragment_residues) == 6:
            # Create the new directory and file names
            new_subdir_name = f"{subdir}_{i + 1}"
            new_subdir_path = os.path.join('../peptide_full', new_subdir_name)
            os.makedirs(new_subdir_path, exist_ok=True)

            new_peptide_pdb_path = os.path.join(new_subdir_path, 'peptide_final.pdb')
            with open(new_peptide_pdb_path, 'w') as new_peptide_file:
                new_peptide_file.writelines(split_pdb_lines)

            # Copy receptor_final.pdb to the new directory
            shutil.copy(receptor_pdb_path, new_subdir_path)

            # Add the new subdirectory name to the list
            new_subdir_list.append(new_subdir_name)

# Step 9: Save the new subdirectory list under peptide_full
with open('../peptide_split.txt', 'w') as new_list_file:
    new_list_file.write("\n".join(new_subdir_list))

# Save the list of subdirectories with missing files
if missing_files_dirs:
    with open('missing_files_dirs.txt', 'w') as missing_file:
        missing_file.write("\n".join(missing_files_dirs))

