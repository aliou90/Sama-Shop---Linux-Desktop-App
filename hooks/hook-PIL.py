from PyInstaller.utils.hooks import collect_data_files, collect_submodules

# Collecter les sous-modules et fichiers nécessaires pour PIL (Pillow)
hiddenimports = collect_submodules('PIL')
datas = collect_data_files('PIL')

