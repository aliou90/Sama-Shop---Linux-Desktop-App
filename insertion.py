 #-------------------------------------------------------------
# Author      :   Aliou Mbengue 
# -------------------------------------------------------------
from library import *

import sqlite3

# Déterminer le répertoire d'application selon le système d'exploitation
if os.name == 'nt':  # Si c'est Windows
    app_database_dir = os.path.join(os.getenv('APPDATA'), 'samashop', 'database')
else:  # Si c'est Linux ou un autre système
    app_database_dir = os.path.join(os.path.expanduser('~'), '.local', 'share', 'samashop', 'database')

print(app_database_dir)

# Utilisez sys._MEIPASS pour accéder aux fichiers après la compilation
if getattr(sys, 'frozen', False):  # L'application est congelée avec PyInstaller
    base_dir = sys._MEIPASS
else:
    base_dir = os.path.dirname(os.path.abspath(__file__))

# Chemin vers la base de données dans le répertoire AppData
db_path = os.path.join(app_database_dir, 'shop.db')

# Connexion à la base de données
conn = sqlite3.connect(db_path)

# Créer un curseur pour exécuter des requêtes SQL
cursor = conn.cursor()

# Insérer les données dans la table
cursor.execute("INSERT INTO customers (name, phone, email, date_in, last_order) VALUES (?, ?, ?, ?, ?)",
               ('John Doe', 123456789, 'john.doe@example.com', '2023-02-25', '2023-02-25'))
cursor.execute("INSERT INTO customers (name, phone, email, date_in, last_order) VALUES (?, ?, ?, ?, ?)",
               ('Jane Wane', None, 'jane.doe@example.com', '2023-02-24', '2023-02-24'))
cursor.execute("INSERT INTO customers (name, phone, email, date_in, last_order) VALUES (?, ?, ?, ?, ?)",
               ('Bob Smith', 987654321, None, '2023-02-23', '2023-02-23'))
cursor.execute("INSERT INTO customers (name, phone, email, date_in, last_order) VALUES (?, ?, ?, ?, ?)",
               ('Alice Johnson', None, 'alice.johnson@example.com', '2023-02-22', '2023-02-22'))
cursor.execute("INSERT INTO customers (name, phone, email, date_in, last_order) VALUES (?, ?, ?, ?, ?)",
               ('David Lee', 555555555, 'david.lee@example.com', '2023-02-21', '2023-02-21'))
cursor.execute("INSERT INTO customers (name, phone, email, date_in, last_order) VALUES (?, ?, ?, ?, ?)",
               ('Sarah Park', 666666666, 'sarah.park@example.com', '2023-02-20', '2023-02-20'))
cursor.execute("INSERT INTO customers (name, phone, email, date_in, last_order) VALUES (?, ?, ?, ?, ?)",
               ('Emily Kim', None, None, '2023-02-19', '2023-02-19'))
cursor.execute("INSERT INTO customers (name, phone, email, date_in, last_order) VALUES (?, ?, ?, ?, ?)",
               ('Michael Brown', 777777777, 'michael.brown@example.com', '2023-02-18', '2023-02-18'))
cursor.execute("INSERT INTO customers (name, phone, email, date_in, last_order) VALUES (?, ?, ?, ?, ?)",
               ('Chris Lee', None, None, '2023-02-17', '2023-02-17'))
cursor.execute("INSERT INTO customers (name, phone, email, date_in, last_order) VALUES (?, ?, ?, ?, ?)",
               ('Julia Kim', 888888888, 'julia.kim@example.com', '2023-02-16', '2023-02-16'))
cursor.execute("INSERT INTO customers (name, phone, email, date_in, last_order) VALUES (?, ?, ?, ?, ?)",
               ('Karen Chen', 999999999, 'karen.chen@example.com', '2023-02-16', '2023-02-16'))

# Insertion de gammes de produits
ranges = ['tissus', 'chaussures', 'sacs', 'bijoux', 'cosmétiques', 'accessoires', 'vêtements', 'maison', 'électronique', 'jouets', 'livres', 'alimentation', 'sport', 'automobile', 'musique', 'cinéma', 'informatique']

for r in ranges:
    cursor.execute("INSERT INTO ranges (name_range) VALUES (?)", (r,))

# Insertion de produits
products = [
    ('Tissu coton', 'tissus', 5000, 2, '2022-02-25'),
    ('Tissu wax', 'tissus', 8000, 3, '2022-02-25'),
    ('Chaussures hommes', 'chaussures', 25000, 1, '2022-02-25'),
    ('Chaussures femmes', 'chaussures', 20000, 1, '2022-02-25'),
    ('Sac à main', 'sacs', 15000, 1, '2022-02-25'),
    ('Bracelet perle', 'bijoux', 3000, 1, '2022-02-25'),
    ('Boucles d\'oreilles', 'bijoux', 5000, 1, '2022-02-25'),
    ('Lotion hydratante', 'cosmétiques', 8000, 1, '2022-02-25'),
    ('Collier pierre', 'bijoux', 10000, 1, '2022-02-25'),
    ('Bague argent', 'bijoux', 12000, 1, '2022-02-25'),
    ('Lunettes de soleil', 'accessoires', 7000, 1, '2022-02-25'),
    ('T-shirt homme', 'vêtements', 10000, 1, '2022-02-25'),
    ('Robe femme', 'vêtements', 20000, 1, '2022-02-25'),
    ('Coussin déco', 'maison', 5000, 1, '2022-02-25'),
    ('Enceinte bluetooth', 'électronique', 40000, 1, '2022-02-25'),
    ('Jouet enfant', 'jouets', 15000, 1, '2022-02-25'),
    ('Livre de cuisine', 'livres', 12000, 1, '2022-02-25'),
    ('Café bio', 'alimentation', 5000, 1, '2022-02-25'),
    ('Chocolat noir', 'alimentation', 2000, 1, '2022-02-25'),
    ('Ballon de foot', 'sport', 10000, 1, '2022-02-25'),
    ('Short de sport', 'sport', 12000, 1, '2022-02-25'),
    ('Tapis de voiture', 'automobile', 15000, 1, '2022-02-25'),
    ('CD musique', 'musique', 8000, 1, '2022-02-25'),
    ('DVD film', 'cinéma', 10000, 1, '2022-02-25'),
    ('Ordinateur portable', 'informatique', 600000, 1, '2022-02-25'),
    ('Souris sans fil', 'informatique', 15000, 1, '2022-02-25') 
     ]
for p in products:
    cursor.execute("INSERT INTO products (name_product, name_range, cost, unit, date_add) VALUES (?, ?, ?, ?, ?)", p)


# Valider la transaction
conn.commit()

# Fermer la connexion
conn.close()