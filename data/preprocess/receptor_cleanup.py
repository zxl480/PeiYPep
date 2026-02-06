import os

# List of standard amino acids
standard_amino_acids = {
    'ALA', 'CYS', 'ASP', 'GLU', 'PHE', 'GLY', 'HIS', 'ILE', 
    'LYS', 'LEU', 'MET', 'ASN', 'PRO', 'GLN', 'ARG', 'SER', 
    'THR', 'VAL', 'TRP', 'TYR'
}

def process_pdb_file(file_path):
    # Read the PDB file
    with open(file_path, 'r') as f:
        lines = f.readlines()

    # Filter out non-standard amino acids and HETATM lines
    new_lines = []
    for line in lines:
        if line.startswith("ATOM"):
            residue_name = line[17:20].strip()
            if residue_name not in standard_amino_acids:
                continue  # Skip lines with non-standard amino acids
        elif line.startswith("HETATM"):
            continue  # Skip all HETATM lines
        new_lines.append(line)

    # If the file was modified, overwrite the original file
    if len(new_lines) != len(lines):
        with open(file_path, 'w') as f:
            f.writelines(new_lines)

def main():
    # Read the peptide_cleanup.txt file
    with open('peptide_cleanup.txt', 'r') as f:
        directories = f.read().splitlines()

    # Process each directory
    for directory_name in directories:
        pdb_path = os.path.join('../pepbdb_clean', directory_name, 'receptor.pdb')
        if os.path.isfile(pdb_path):
            process_pdb_file(pdb_path)

if __name__ == "__main__":
    main()

