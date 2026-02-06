package require psfgen
topology top_all36_prot.rtf
segment P {pdb peptide.pdb}
coordpdb peptide.pdb P
guesscoord
writepdb peptide_temp.pdb

mol new peptide_temp.pdb
set a [atomselect top "segname P and noh"]
$a writepdb peptide_final.pdb

segment R {pdb receptor.pdb}
coordpdb receptor.pdb R
guesscoord
writepdb receptor_temp.pdb

mol new receptor_temp.pdb
set b [atomselect top "segname R and noh"]
$b writepdb receptor_final.pdb
quit
