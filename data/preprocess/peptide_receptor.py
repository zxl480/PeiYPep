import os
import json
import random
from Bio import PDB

'''
def get_sequence_from_pdb(pdb_path):
    """Extract sequence from a PDB file in one-letter amino acid code."""
    parser = PDB.PDBParser(QUIET=True)
    structure = parser.get_structure('protein', pdb_path)

    # Use the PPBuilder to get peptides (continuous stretches of amino acids)
    ppb = PDB.PPBuilder()
    peptides = ppb.build_peptides(structure)
    
    # Combine all peptide sequences into a single string in one-letter code
    sequence = ""
    for peptide in peptides:
        sequence += str(peptide.get_sequence())  # Already in one-letter code
    
    return sequence
'''

def get_sequence_from_pdb(pdb_path):
    """Extract sequence from a PDB file in one-letter amino acid code."""
    parser = PDB.PDBParser(QUIET=True)
    structure = parser.get_structure('protein', pdb_path)

    # Map standard amino acid three-letter codes to one-letter codes
    aa_map = {
        'ALA': 'A', 'CYS': 'C', 'ASP': 'D', 'GLU': 'E', 'PHE': 'F',
        'GLY': 'G', 'HIS': 'H', 'ILE': 'I', 'LYS': 'K', 'LEU': 'L',
        'MET': 'M', 'ASN': 'N', 'PRO': 'P', 'GLN': 'Q', 'ARG': 'R',
        'SER': 'S', 'THR': 'T', 'VAL': 'V', 'TRP': 'W', 'TYR': 'Y'
    }

    # Extract all residues and concatenate their one-letter codes
    sequence = ""
    for model in structure:
        for chain in model:
            for residue in chain:
                # Only consider standard amino acids (excluding water and other non-standard residues)
                if PDB.is_aa(residue, standard=True):
                    three_letter_code = residue.get_resname()
                    one_letter_code = aa_map.get(three_letter_code)
                    if one_letter_code:
                        sequence += one_letter_code

    return sequence
    
def process_directory(base_path, subdirs_file, output_json_file):
    """Process each subdirectory and save all data to a single JSON file."""
    # Read subdirectory names
    with open(subdirs_file, 'r') as file:
        subdirs = [line.strip() for line in file]

    valid_data = []

    # Collect all valid peptide-receptor data
    for subdir in subdirs:
        subdir_path = os.path.join(base_path, subdir)
        peptide_pdb = os.path.join(subdir_path, 'peptide_final.pdb')
        receptor_pdb = os.path.join(subdir_path, 'receptor_final.pdb')
        print(f"Processing subdirectory: {subdir}")

        # Check if files exist and are not empty
        if (not os.path.exists(peptide_pdb) or not os.path.exists(receptor_pdb) or
            os.path.getsize(peptide_pdb) == 0 or os.path.getsize(receptor_pdb) == 0):
            print(f"Files missing or empty in {subdir_path}")
            continue

        # Get sequences
        try:
            peptide_sequence = get_sequence_from_pdb(peptide_pdb); 
            receptor_sequence = get_sequence_from_pdb(receptor_pdb); 
        except Exception as e:
            print(f"Error extracting sequences from {subdir_path}: {e}")
            continue

        # Store data for shuffling
        valid_data.append({
            "name": subdir,
            "peptide": peptide_sequence,
            "receptor": receptor_sequence
        })

    # Prepare combined data
    combined_data = []
    for idx, data in enumerate(valid_data):
        combined_data.append({
                "name": data['name'],
                "peptide": data['peptide'],
                "receptor": data['receptor'],
                "Value": 1         
        })

    # Save combined data to a single JSON file
    try:
        with open(output_json_file, 'w') as json_file:
            json.dump(combined_data, json_file, indent=4)
        print(f"All data saved to: {output_json_file}")
    except Exception as e:
        print(f"Error saving JSON file {output_json_file}: {e}")

# Example usage
base_path = 'peptide_full'
subdirs_file = 'peptide_split.txt'
output_json_file = 'peptide_receptor.json'
process_directory(base_path, subdirs_file, output_json_file)

