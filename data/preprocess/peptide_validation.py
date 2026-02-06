def read_subdirectory_info(peptide_clean_file_path):
    subdirectory_info = []
    with open(peptide_clean_file_path, 'r') as file:
        for line in file:
            parts = line.strip().split(':')
            subdirectory_name = parts[0].strip()
            subdirectory_info.append(subdirectory_name)
    return subdirectory_info

def check_all_heavy_atoms_coords(pdb_file):
    # Define heavy atom requirements for each residue
    heavy_atoms = {
        'ALA': {'N', 'CA', 'C', 'O', 'CB'},
        'ARG': {'N', 'CA', 'C', 'O', 'CB', 'CG', 'CD', 'NE', 'CZ', 'NH1', 'NH2'},
        'ASN': {'N', 'CA', 'C', 'O', 'CB', 'CG', 'OD1', 'ND2'},
        'ASP': {'N', 'CA', 'C', 'O', 'CB', 'CG', 'OD1', 'OD2'},
        'CYS': {'N', 'CA', 'C', 'O', 'CB', 'SG'},
        'GLU': {'N', 'CA', 'C', 'O', 'CB', 'CG', 'CD', 'OE1', 'OE2'},
        'GLN': {'N', 'CA', 'C', 'O', 'CB', 'CG', 'CD', 'OE1', 'NE2'},
        'GLY': {'N', 'CA', 'C', 'O'},
        'HIS': {'N', 'CA', 'C', 'O', 'CB', 'CG', 'ND1', 'CD2', 'CE1', 'NE2'},
        'ILE': {'N', 'CA', 'C', 'O', 'CB', 'CG1', 'CG2', 'CD1'},
        'LEU': {'N', 'CA', 'C', 'O', 'CB', 'CG', 'CD1', 'CD2'},
        'LYS': {'N', 'CA', 'C', 'O', 'CB', 'CG', 'CD', 'CE', 'NZ'},
        'MET': {'N', 'CA', 'C', 'O', 'CB', 'CG', 'SD', 'CE'},
        'PHE': {'N', 'CA', 'C', 'O', 'CB', 'CG', 'CD1', 'CD2', 'CE1', 'CE2', 'CZ'},
        'PRO': {'N', 'CA', 'C', 'O', 'CB', 'CG', 'CD'},
        'SER': {'N', 'CA', 'C', 'O', 'CB', 'OG'},
        'THR': {'N', 'CA', 'C', 'O', 'CB', 'OG1', 'CG2'},
        'TRP': {'N', 'CA', 'C', 'O', 'CB', 'CG', 'CD1', 'CD2', 'NE1', 'CE2', 'CE3', 'CZ2', 'CZ3'},
        'TYR': {'N', 'CA', 'C', 'O', 'CB', 'CG', 'CD1', 'CD2', 'CE1', 'CE2', 'CZ', 'OH'},
        'VAL': {'N', 'CA', 'C', 'O', 'CB', 'CG1', 'CG2'},
    }
    
    residue_coords_status = {}
    
    with open(pdb_file, 'r') as file:
        for line in file:
            if line.startswith('ATOM') or line.startswith('HETATM'):
                residue_name = line[17:20].strip()
                residue_id = line[22:26].strip()
                atom_name = line[12:16].strip()
                
                residue_key = (residue_name, residue_id)
                
                if residue_key not in residue_coords_status:
                    residue_coords_status[residue_key] = set(heavy_atoms.get(residue_name, []))
                
                residue_coords_status[residue_key].discard(atom_name)
    
    # Check if there are any residues with missing heavy atom coordinates
    missing_atoms_residues = {residue_key for residue_key, missing_atoms in residue_coords_status.items() if missing_atoms}
    
    return missing_atoms_residues

def process_pdb_files(base_directory, subdirectory_info):
    results = []
    
    for subdirectory_name  in subdirectory_info:
        peptide_pdb = f"{base_directory}/{subdirectory_name}/peptide_final.pdb"
        receptor_pdb = f"{base_directory}/{subdirectory_name}/receptor_final.pdb"
        peptide_missing_residues = check_all_heavy_atoms_coords(peptide_pdb)
        receptor_missing_residues = check_all_heavy_atoms_coords(receptor_pdb)
        print (subdirectory_name,peptide_missing_residues,receptor_missing_residues)  
        # If there are missing residues, denote as '0', otherwise '1'
        peptide_complete = '0' if peptide_missing_residues else '1'
        receptor_complete = '0' if receptor_missing_residues else '1'
        
        results.append({
            'subdirectory': subdirectory_name,
            'peptide_complete': peptide_complete,
            'receptor_complete': receptor_complete
        })
    
    return results

def save_results(results, output_file_path):
    with open(output_file_path, 'w') as file:
        file.write("Subdirectory Binary_Value Peptide_Complete Receptor_Complete\n")
        for result in results:
            file.write(f"{result['subdirectory']}  {result['peptide_complete']} {result['receptor_complete']}\n")

# Example usage
peptide_clean_file_path = '../peptide_split.txt'
base_directory = '../peptide_full'
output_file_path = 'peptide_validation.txt'

subdirectory_info = read_subdirectory_info(peptide_clean_file_path)
results = process_pdb_files(base_directory, subdirectory_info)
save_results(results, output_file_path)

