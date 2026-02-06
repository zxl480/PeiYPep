import MDAnalysis as mda
from MDAnalysis.analysis.distances import distance_array
import os

# Define the main directory containing all the subdirectories
main_directory = 'peptide_full'

# Read the list of subdirectory names from peptide_split.txt
with open('peptide_split.txt', 'r') as f:
    subdirs = [line.strip() for line in f.readlines()]

# Iterate over each subdirectory
for subdir in subdirs:
    peptide_path = os.path.join(main_directory, subdir, 'peptide_final.pdb')
    receptor_path = os.path.join(main_directory, subdir, 'receptor_final.pdb')
    
    # Check if both PDB files exist
    if os.path.exists(peptide_path) and os.path.exists(receptor_path):
        try:
            # Load the peptide and protein PDB files
            u_peptide = mda.Universe(peptide_path)
            u_protein = mda.Universe(receptor_path)

            # Select all atoms from the peptide
            peptide_atoms = u_peptide.select_atoms('all')

            # Select all protein residues
            protein_residues = u_protein.select_atoms('protein')

            # Find residues with any atom within 4 Å of the peptide
            selected_residues = []

            for res in protein_residues.residues:
                # Get all atoms in the current residue
                res_atoms = res.atoms
                # Compute the minimum distance between this residue's atoms and the peptide atoms
                dist_matrix = distance_array(res_atoms.positions, peptide_atoms.positions)

                # If any distance is less than 4 Å, select the residue
                if (dist_matrix < 4.0).any():
                    selected_residues.append(res)

            # If selected residues are found, create a new Universe and save to pocket.pdb
            if selected_residues:
                selected_universe = mda.Merge(*[res.atoms for res in selected_residues])
                pocket_pdb_path = os.path.join(main_directory, subdir, 'pocket.pdb')
                selected_universe.atoms.write(pocket_pdb_path)
                print(f'Successfully created {pocket_pdb_path}')

            else:
                print(f'No residues within 4 Å found for peptide in {subdir}, skipping.')

        except Exception as e:
            print(f'Error processing {subdir}: {e}')
    else:
        print(f'Missing peptide or receptor PDB files in {subdir}, skipping.')

