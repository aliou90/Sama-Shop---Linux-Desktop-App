#-------------------------------------------------------------
# Author      :   Aliou Mbengue  & Sokhna Ndioba Mbacké Faye
# -------------------------------------------------------------
from library import *

# Déterminer le répertoire d'application selon le système d'exploitation
if os.name == 'nt':  # Si c'est Windows
    app_database_dir = os.path.join(os.getenv('APPDATA'), 'samashop', 'database')
else:  # Si c'est Linux ou un autre système
    app_database_dir = os.path.join(os.path.expanduser('~'), '.local', 'share', 'samashop', 'database')

# Créer le répertoire de la base de données si nécessaire
os.makedirs(app_database_dir, exist_ok=True)

# Utilisez sys._MEIPASS pour accéder aux fichiers après la compilation
if getattr(sys, 'frozen', False):  # L'application est congelée avec PyInstaller
    base_dir = sys._MEIPASS
else:
    base_dir = os.path.dirname(os.path.abspath(__file__))

# Chemin vers la base de données dans le répertoire AppData
db_path = os.path.join(app_database_dir, 'shop.db')

# Connexion à la base de données
conn = sqlite3.connect(db_path)
#--------------------------------------------------------------
#   CRÉATION DE LA TABLE admin (Les administrateurs)
#--------------------------------------------------------------
cur1 = conn.cursor()
create_admin = "CREATE TABLE IF NOT EXISTS admin (my_id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,my_name TEXT, my_pass TEXT NOT NULL)"
cur1.execute(create_admin)

#--------------------------------------------------------------
#   CRÉATION DE LA TABLE customers (Les clients)
#--------------------------------------------------------------
cur2 = conn.cursor()
create_customers = "CREATE TABLE IF NOT EXISTS customers \
    (id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT, \
        name TEXT NOT NULL, \
            phone INTEGER, \
                email TEXT, \
                    date_in TEXT, \
                        last_order TEXT, \
                            deleted INTEGER NOT NULL DEFAULT 0 \
                        )"
cur2.execute(create_customers)
#--------------------------------------------------------------
#   CRÉATION DE LA TABLE ranges (Les gammes de produits)
#--------------------------------------------------------------
cur3 = conn.cursor()
create_ranges = "CREATE TABLE IF NOT EXISTS ranges \
    (name_range TEXT NOT NULL PRIMARY KEY, deleted INTEGER NOT NULL DEFAULT 0)"
cur3.execute(create_ranges)
#--------------------------------------------------------------
#   CRÉATION DE LA TABLE products (Les produits)
#--------------------------------------------------------------
cur4 = conn.cursor()
create_products = "CREATE TABLE IF NOT EXISTS products \
    (id_product INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT, \
        name_product TEXT NOT NULL , \
            name_range TEXT NOT NULL, \
                cost INTEGER NOT NULL, \
                    unit INTEGER  DEFAULT 1, \
                        date_add TEXT, \
                            deleted INTEGER NOT NULL DEFAULT 0, \
                            CONSTRAINT fk3 FOREIGN KEY (name_range) REFERENCES ranges (name_range))"
cur4.execute(create_products)
#--------------------------------------------------------------
#   CRÉATION DE LA TABLE orders (Les commandes)
#--------------------------------------------------------------
cur5 = conn.cursor()
create_orders = "CREATE TABLE IF NOT EXISTS orders \
    ( id_order INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT, \
        id_customer INTEGER NOT NULL, \
            total_cost INTEGER NOT NULL, \
                state INTEGER NOT NULL, \
                    date_order TEXT, \
                        date_delivery TEXT, \
                        deleted INTEGER NOT NULL DEFAULT 0, \
                        CONSTRAINT fk4 FOREIGN KEY (id_customer) REFERENCES customers (id_customer))"
cur5.execute(create_orders)
#--------------------------------------------------------------
#   CRÉATION DE LA TABLE contain (Les contenues des commandes)
#--------------------------------------------------------------
cur6 = conn.cursor()
create_contain = "CREATE TABLE IF NOT EXISTS contain \
    (id_order INTEGER NOT NULL, \
        id_product INTEGER NOT NULL, \
            unit INTEGER DEFAULT 1, \
                cost INTEGER NOT NULL, \
                    CONSTRAINT fk5 FOREIGN KEY (id_product) REFERENCES products (id_product), \
                        CONSTRAINT fk6 FOREIGN KEY (id_order) REFERENCES orders (id_order))"
cur6.execute(create_contain)

conn.commit()
conn.close()