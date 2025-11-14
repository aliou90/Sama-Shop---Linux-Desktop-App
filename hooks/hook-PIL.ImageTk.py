from PyInstaller.utils.hooks import collect_submodules, collect_data_files

# Collecter les sous-modules et fichiers nécessaires pour PIL.ImageTk
hiddenimports = collect_submodules('PIL.ImageTk')
datas = collect_data_files('PIL.ImageTk')

# Ajouter explicitement le fichier _tkinter_finder
hiddenimports.append('PIL._tkinter_finder')

