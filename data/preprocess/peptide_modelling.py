import os
import shutil
import subprocess

# File containing subdirectory names
subdirectory_file = "peptide_cleanup.txt"

# Paths
template_path = "./template/"
destination_base_path = "../pepbdb_clean/"

def process_subdirectory(subdirectory):
    subdirectory = subdirectory.strip()

    print(f"Processing subdirectory: {subdirectory}")

    destination_path = os.path.join(destination_base_path, subdirectory)
    print(destination_path)
    # Check if the destination directory exists
    if not os.path.isdir(destination_path):
        print(f"Subdirectory {subdirectory} does not exist. Skipping...")
        return

    # Copy files from template to the subdirectory
    print(f"Copying template files to {subdirectory}")
    try:
        for filename in os.listdir(template_path):
            src = os.path.join(template_path, filename)
            dst = os.path.join(destination_path, filename)
            shutil.copy(src, dst)
        print("Copy command finished")
    except Exception as e:
        print(f"Error copying files to {subdirectory}: {e}")
        return

    # Change to the subdirectory
    os.chdir(destination_path)
    print(f"Now in directory: {os.getcwd()}")

    # Run the VMD commands
    try:
        subprocess.run(['vmd', '-dispdev', 'text', '-e', 'all_commands.tcl'], check=True)
        print("VMD command finished")
    except subprocess.CalledProcessError as e:
        print(f"Error running VMD command: {e}")
        return

    # Modify receptor_final.pdb
    modify_file('receptor_final.pdb')

    # Modify peptide_final.pdb
    modify_file('peptide_final.pdb')

    # Change back to the original directory
    os.chdir('../../ProcessPDB')
    print(f"Finished processing {subdirectory}")
    print("-----------------------------")

def modify_file(filename):
    if os.path.isfile(filename):
        print(f"Modifying {filename}")
        try:
            with open(filename, 'r') as file:
                lines = file.readlines()
            with open(filename, 'w') as file:
                for line in lines:
                    line = line.replace('OT1', 'O  ')
                    if ' OT2' not in line:
                        file.write(line)
        except Exception as e:
            print(f"Error modifying {filename}: {e}")
    else:
        print(f"{filename} not found in {os.getcwd()}")

def main():
    # Read subdirectory names from the file
    with open(subdirectory_file, 'r') as file:
        subdirectories = file.readlines()

    for subdirectory in subdirectories:
        process_subdirectory(subdirectory)

    print("All subdirectories processed.")

if __name__ == "__main__":
    main()

