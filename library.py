#-------------------------------------------------------------
# Author      :   Aliou Mbengue 
# -------------------------------------------------------------
# -*- coding: utf-8 -*-
import sys
from cProfile import label
from fileinput import filename
import profile
import tkinter as tk
from tkinter import *
from tkinter import ttk
if sys.platform.startswith('win'):
    # Importer seulement sur Windows 
    import win32api  #from pypiwin32 library
import subprocess       # Impression sous Linux
from tkinter import filedialog 
import os
import os.path
from pathlib import Path
from PIL import Image, ImageTk
import sqlite3
import matplotlib
import matplotlib.pyplot as plt             # Taçage de graphique
matplotlib.use('TkAgg')  # forcer Matplotlib à utiliser un backend interactif
from matplotlib import image, style
from datetime import datetime, timedelta
import openpyxl
import time
import shutil
import tkinter.messagebox as MessageBox
import re
import numpy as np
from pynput import keyboard                 # Détection clavier
import threading