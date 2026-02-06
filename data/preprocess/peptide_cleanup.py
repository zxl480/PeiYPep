import os
import shutil

# Define paths
txt_file_path = 'peptidelist.txt'
results_file_path = 'peptide_cleanup.txt'
parent_directory = '../pepbdb'
new_directory = '../pepbdb_clean'

# List of standard amino acids
standard_amino_acids = set([
    'ALA', 'ARG', 'ASN', 'ASP', 'CYS', 'GLU', 'GLN', 'GLY', 'HIS',
    'ILE', 'LEU', 'LYS', 'MET', 'PHE', 'PRO', 'SER', 'THR', 'TRP',
    'TYR', 'VAL'
])

def extract_sequence_with_residue_numbers(pdb_file):
    """
    Extracts the sequence and maps residue numbers to residue names.
    
    Parameters:
    pdb_file (str): Path to the PDB file.
    
    Returns:
    tuple: A list of residues with their corresponding residue numbers and a dictionary mapping residue numbers to residue names.
    """
    sequence_with_numbers = []
    seen_residues = set()
    
    with open(pdb_file, 'r') as file:
        for line in file:
            if line.startswith('ATOM') or line.startswith('HETATM'):
                residue_name = line[17:20].strip()
                residue_number = int(line[22:26].strip())

                if residue_number not in seen_residues:
                    seen_residues.add(residue_number)
                    sequence_with_numbers.append((residue_name, residue_number))
    
    return sequence_with_numbers

def split_sequence_with_residue_numbers(sequence_with_numbers):
    """
    Splits a sequence into contiguous segments of standard amino acids and maps to residue numbers.
    
    Parameters:
    sequence_with_numbers (list): List of tuples (residue_name, residue_number).
    
    Returns:
    list: A list of segments, where each segment is a tuple of (residue_name, residue_number).
    """
    segments = []
    current_segment = []
    current_segment_residue_numbers = set()
    
    for residue_name, residue_number in sequence_with_numbers:
        if residue_name in standard_amino_acids:
            current_segment.append((residue_name, residue_number))
            current_segment_residue_numbers.add(residue_number)
        else:
            if len(current_segment) >= 6:
                segments.append((current_segment, current_segment_residue_numbers))
            current_segment = []
            current_segment_residue_numbers = set()
    
    if len(current_segment) >= 6:
        segments.append((current_segment, current_segment_residue_numbers))
    
    return segments

def extract_segment(pdb_file, segment_residue_numbers):
    """
    Extracts a segment from the PDB file based on residue numbers and saves to a new file.
    
    Parameters:
    pdb_file (str): Path to the original PDB file.
    segment_residue_numbers (set): Set of residue numbers for the segment.
    
    Returns:
    str: Path to the new segment PDB file.
    """
    segment_lines = []

    with open(pdb_file, 'r') as file:
        for line in file:
            if line.startswith('ATOM') or line.startswith('HETATM'):
                residue_number = int(line[22:26].strip())
                if residue_number in segment_residue_numbers:
                    segment_lines.append(line)

    segment_pdb_file = os.path.join(new_directory, 'peptide.pdb')
    
    with open(segment_pdb_file, 'w') as file:
        file.writelines(segment_lines)

    return segment_pdb_file

# Read directory names from the text file
subdirectories = []
with open(txt_file_path, 'r') as file:
    for line in file:
        columns = line.strip().split()
        base_name = columns[0]
        suffix = columns[1]
        subdirectories.append(f"{base_name}_{suffix}")

# Prepare to save results
if not os.path.exists(new_directory):
    os.makedirs(new_directory)

new_subdirectories = []

with open(results_file_path, 'w') as results_file:
    for subdirectory in subdirectories:
        peptide_path = os.path.join(parent_directory, subdirectory, 'peptide.pdb')
        receptor_path = os.path.join(parent_directory, subdirectory, 'receptor.pdb')

        if os.path.isfile(peptide_path):
            sequence_with_numbers = extract_sequence_with_residue_numbers(peptide_path)
            #print(sequence_with_numbers)
            if all(residue_name in standard_amino_acids for residue_name, _ in sequence_with_numbers):
                # Copy entire subdirectory if all residues are standard
                new_subdir = os.path.join(new_directory, subdirectory)
                if not os.path.exists(new_subdir):
                    os.makedirs(new_subdir)
                shutil.copy(peptide_path, new_subdir)
                shutil.copy(receptor_path, new_subdir)
                results_file.write(f"{subdirectory}\n")
                new_subdirectories.append(subdirectory)
            else:
                # Process and split segments if non-standard residues are present
                segments = split_sequence_with_residue_numbers(sequence_with_numbers)
                segment_index = 0
                for segment, segment_residue_numbers in segments:
                    segment_file = extract_segment(peptide_path, segment_residue_numbers)
                    
                    new_subdir = os.path.join(new_directory, f"{subdirectory}_{segment_index}")
                    if not os.path.exists(new_subdir):
                        os.makedirs(new_subdir)
                    shutil.copy(segment_file, new_subdir)
                    shutil.copy(receptor_path, new_subdir)
                    
                    # Update results
                    results_file.write(f"{subdirectory}_{segment_index}\n")
                    new_subdirectories.append(f"{subdirectory}_{segment_index}")
                    segment_index += 1
                    os.remove(segment_file)

                # Debug information
                print(f"Subdirectory: {subdirectory}")
                print(f"Segments: {segments}")

        print(f"Processed {subdirectory}")

print("All files processed and results saved.")


with open('peptide_cleanup.txt', 'w') as file:
    for new_subdirectory in new_subdirectories:
        file.write(f"{new_subdirectory}\n")

