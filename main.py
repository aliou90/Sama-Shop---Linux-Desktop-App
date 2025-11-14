#----------------------------------------------------------------------------
# Author      :   Aliou Mbengue
developer = {'name': 'Aliou Mbengue'}
# ---------------------------------------------------------------------------
# -*- coding: utf-8 -*-
#----------------------------------------------------------------------------
from library import *
#----------------------------------------------------------------------------
#--INITIALISATION DE LA BASE DE DONNÉES
#----------------------------------------------------------------------------
from connexion import * #-- db_path et app_database_dir sont sur connexion.py
#----------------------------------------------------------------------------------
# Vérification et copie des papiers d'impression
#----------------------------------------------------------------------------------
def verify_print_paper():
    if not os.path.exists(old_text_file_path):
        shutil.copy(new_text_file_path, old_text_file_path)

    if not os.path.exists(old_excel_file_path):
        shutil.copy(new_excel_file_path, old_excel_file_path)
    root.after(10000, verify_print_paper) # Vérification chaque 10 secondes

#-----------------------------------------------------------------------------------
#   GESTION DES CHEMINS DE FICHIERS - CHEMIN ABSOLU
#-----------------------------------------------------------------------------------
def resource_path(relative_path):
    """Obtenir le chemin absolu pour les fichiers inclus avec PyInstaller."""
    try:
        # PyInstaller crée un répertoire temporaire et y stocke les fichiers.
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)

#----------------------------------------------------------------------------------
#----------------------------- FONCTIONS D'AUTHENTIFICATION DE L'ADMINISTRATEUR
#---------------------------------------------------------------------------------
def login(event=None):           #---- FONCTION DE CONNEXION
    if connexion_entry.get() == enterprise['password'] :
        connexion_msg.destroy()
        connexion_entry.destroy()
        btn_enter.destroy()
        connexion_label.destroy()
        btn_hv.destroy()
        #root.config(menu = my_menu, width = 200)
        ok = f"Bienvenue sur l'interface de gestion de {enterprise['name']} .... !"
        alert_msg['text'] = ok
        alert_msg['bg'] = bg_success
        global btn_logout 
        btn_logout = tk.Button(root,image = disconnect, width=20, height=20, bg='black', border=5, command = logout)
        btn_logout.place(x=7,y=10)
    else:
        root.bell()
        nook = "Mot de passe incorecte"
        connexion_msg['text'] = nook

def logout():               #---- FONCTION DE DÉCONNEXION
    #-------------------------------------------------------------------------------------------------
    #--------FORMULAIRE DE CONNEXION------------------------------------------------------------------
    #-------------------------------------------------------------------------------------------------
    global connexion_label
    connexion_label=tk.Label(root,image = cover,font=("Roboto" ,  18))
    connexion_label.place(x=0,y=45, width=1200,height=570)
    global connexion_entry
    connexion_entry=tk.Entry(root,show='●', font=("Roboto" ,  15) )
    connexion_entry.bind('<Return>', login)
    connexion_entry.place(x=450,y=370, width=245)
    connexion_entry.bind('<Enter>', signup_please)
    #-----------AFICHER CACHER MOT DE PASSE
    hidden = True
    global btn_hv
    btn_hv=tk.Button(root,image=view,width=30,height=20,font='Times 15 bold',bg='white',command=s_h_entry)
    btn_hv.place(x=660,y=371)
    #-------- Bouton Entrer
    global btn_enter
    btn_enter=tk.Button(root, text="Entrer",font='Times 8 bold',bg='blue', fg="white",command=login)
    btn_enter.place(x=695,y=371)

    #---------Label de dialogue de connexion
    global connexion_msg
    connexion_msg = tk.Label(root, text = 'Entrer votre mot de passe ',font=('Times new roman', 15))
    connexion_msg.place(x=450,y=420, width=300,height=50)
    connexion_msg.bind('<Enter>', signup_please)
    #-------Destruction bouton de déconnexion
    btn_logout.destroy()

def signup_please(event):   #---- FONTION POUR DEMANDER MOT DE PASSE 
    global connexion_msg
    connexion_msg['text'] = 'Entrer votre mot de passe'

def s_h_entry():            #---- FONCTIONS POUR AFFICHER OU CACHER LE MOT DE PASSE
    global hidden
    if hidden:
        connexion_entry['show'] = ''
        btn_hv['image'] = hide
    else:
        connexion_entry['show'] = '●'
        btn_hv['image'] = view
    hidden = not hidden
        
#----------------------------------------------------------------------------------
#----------------------------- Validation d'email
#---------------------------------------------------------------------------------
def validate_email(email):
    # Modèle d'expression régulière pour valider une adresse e-mail
    pattern = r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$'

    # Vérification de la correspondance avec le modèle d'expression régulière
    if re.match(pattern, email):
        return True  # L'e-mail est valide
    else:
        return False  # L'e-mail n'est pas valide        

#----------------------------------------------------------------------------------------------
#----------------------------- fonction pour extraire les premiers chiffres numériques
#----------------------------------------------------------------------------------------------
def extract_first_digits(s):
    digits = ''
    for char in s:
        if char.isdigit():
            digits += char
        else:
            break
    return int(digits) if digits else None

#----------------------------------------------------------------------------------
#----------------------------- NÉTTOYAGE DES DONNÉES INUTILISÉES
#---------------------------------------------------------------------------------
def clean_unused_data():
    try:
        # Connexion à la base de données
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        # Suppression des clients supprimés et inutilisés pour les statistiques
        cursor.execute("SELECT id FROM customers WHERE deleted = 1")
        deleted_customer_ids = cursor.fetchall()

        for customer_id in deleted_customer_ids:
            cursor.execute("SELECT COUNT(*) FROM orders WHERE id_customer = ?", (customer_id[0],))
            order_count = cursor.fetchone()[0]
            # Suppression définitive
            if order_count == 0:
                cursor.execute("DELETE FROM customers WHERE id = ?", (customer_id[0],))

        # Sélectionner les identifiants des catégories supprimées
        cursor.execute("SELECT name_range FROM ranges WHERE deleted = 1")
        deleted_range_names = cursor.fetchall()

        # Vérifier si ces catégories ont des produits dans les commandes (table 'contain')
        for range_name in deleted_range_names:
            cursor.execute("""
                SELECT COUNT(products.id_product) 
                FROM contain 
                JOIN products ON contain.id_product = products.id_product 
                WHERE products.name_range = ?
                """, range_name)
            product_count = cursor.fetchone()[0]

            # Si la catégorie n'a pas de produit dans les commandes, 
            # supprimer la catégorie et ses produits
            if product_count == 0:
                cursor.execute("DELETE FROM products WHERE name_range = ?", range_name)
                cursor.execute("DELETE FROM ranges WHERE name_range = ?", range_name)

        # Suppression des produits inutilisés
        cursor.execute("SELECT id_product FROM products WHERE deleted = 1")
        product_ids = cursor.fetchall()

        for product_id in product_ids:
            cursor.execute("SELECT COUNT(*) FROM contain WHERE id_product = ?", (product_id[0],))
            contain_count = cursor.fetchone()[0]
            # Suppression définitive
            if contain_count == 0:
                cursor.execute("DELETE FROM products WHERE id_product = ?", (product_id[0],))

        # Supprimer difinitivement les contenus associés aux commandes non réglées et supprimées
        cursor.execute("""
            DELETE FROM contain
            WHERE id_order IN (
                SELECT o.id_order
                FROM orders AS o
                WHERE o.state = 0 AND o.deleted = 1
            )
        """)
        # Supprimer difinitivement les commandes non réglées et supprimées
        cursor.execute("""
            DELETE FROM orders
            WHERE state = 0 AND deleted = 1
        """)

        # Mettre à jour le coût de chaque commande de produit dans la table ``contain`` :
        cursor.execute("""
            UPDATE contain 
            SET cost = contain.unit * (
                SELECT cost
                FROM products 
                WHERE products.id_product = contain.id_product
            )
            WHERE contain.id_order IN (
                SELECT id_order
                FROM orders 
                WHERE state = 0
            )
        """)

        # Mettre à jour le coût total de chaque commande dans la table ``orders`` :
        update_orders_total_cost = cursor.execute("""
            UPDATE orders
            SET total_cost = (
                SELECT SUM(c.cost)
                FROM contain AS c
                WHERE c.id_order = orders.id_order
            )
        """)

        # Commit et fermeture de la connexion à la base de données
        conn.commit()

    except Exception as e:
        print(f"Une erreur s'est produite : {e}")
    finally:
        conn.close()

    # Attendre 10 minutes avant la prochaine exécution
    root.after(600000, clean_unused_data)

#----------------------------------------------------------------------------------
#----------------------------- FONCTIONS DE GESTION BARRE D'ALERTE
#---------------------------------------------------------------------------------
def alert_close():  #---- FERMETURE DE LA BARRE D'ALERTE
    alert_msg['text'] = ''
    alert_msg['bg'] = bg_primary  
    close_alert['command'] = None
    close_alert['image'] = ss_ico

#----------------------------------------------------------------------------------
#----------------------------- FONCTIONS POUR FAIRE CLIGNOTER LA MEILLEUR PRODUIT
#---------------------------------------------------------------------------------    
def toggle_best_product_color(label, color1, color2, color3, color4):
    current_color = label['foreground']
    new_color = color2 if current_color == color1 else color3 if current_color == color2 else color4 if current_color == color3 else color1
    label.config(fg=new_color)
    # Change la couleur toutes les 1000 millisecondes
    label.after(1000, toggle_best_product_color, label, color1, color2, color3, color4)  

#----------------------------------------------------------------------------------
#----------------------------- TABLEAU DE CLASSIFICATION DES PRODUIT (Ventes) 
#---------------------------------------------------------------------------------
def best_product_classification_details():
    # Détails des ventes du produit sélectionné
    def product_sales_by_month(event):
        # Récupérer l'id et le produit des éléments sélectionnés dans le treeview
        selected_item = tree.item(tree.selection())
        product_id = selected_item['text']  # Récupère la valeur de la première colonne ('ID')
        product_name = selected_item['values'][1]  # Récupère la valeur de la deuxième colonne ('Nom du Produit')
        sales_count = selected_item['values'][2]  # Récupère la valeur de la troisième colonne ('Nombre de Ventes')

        # Connexion à la base de données
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        # Requête SQL pour récupérer les ventes du produit sélectionné par mois (dans l'ordre décroissant)
        cursor.execute("""
            SELECT strftime('%Y-%m', o.date_delivery) AS month, SUM(c.unit) AS sales_count
            FROM orders o
            JOIN contain c ON o.id_order = c.id_order
            JOIN products p ON c.id_product = p.id_product
            WHERE p.id_product = ?
            GROUP BY month
            ORDER BY month DESC
        """, (int(product_id),))

        # Récupération des résultats de la requête
        sales_by_month = cursor.fetchall()

        # Création d'un Toplevel pour afficher les ventes par mois du produit sélectionné
        sales_top = tk.Toplevel(root)
        sales_top.title(f"Ventes par mois de '{product_name}'")

        # Création d'un Treeview pour afficher les ventes par mois
        sales_tree = ttk.Treeview(sales_top, columns=('Month', 'Sales'), show='headings')
        sales_tree.heading('Month', text='Mois')
        sales_tree.heading('Sales', text='Nombre de Ventes')

        # Remplissage du Treeview avec les données récupérées
        for row in sales_by_month:
            sales_tree.insert('', 'end', values=row)

        # Affichage du Treeview dans le Toplevel
        sales_tree.pack()

        # Fermeture de la connexion à la base de données
        conn.close()

    # Fermer tous les Toplevel existants
    for widget in tk.Toplevel.winfo_children(root):
        if isinstance(widget, tk.Toplevel):
            widget.destroy()

    # Création d'un Toplevel
    top = tk.Toplevel()

    # Positionner le Toplevel sur la haut/gauche de l'écran
    window_width = top.winfo_reqwidth()
    window_height = top.winfo_reqheight()
    screen_width = top.winfo_screenwidth()
    screen_height = top.winfo_screenheight()
    x_coordinate = 0  # Position sur la gauche de l'écran
    y_coordinate = 0  # Position en haut de l'écran
    # Positionner le Toplevel
    top.geometry(f"+{x_coordinate}+{y_coordinate}")
    # Mettre à jour les modifications d'affichage
    top.update_idletasks()

    # Se connecter à la base de données
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    # Récupérer les produits avec le nombre total d'unités vendues ce mois-ci
    cursor.execute("""
        SELECT p.id_product as product_id, r.name_range AS range_name, p.name_product AS product_name, SUM(c.unit) AS total_units_sold
        FROM ranges r
        JOIN products p ON r.name_range = p.name_range
        JOIN contain c ON p.id_product = c.id_product
        JOIN orders o ON c.id_order = o.id_order
        WHERE o.state = 1 AND strftime('%Y-%m', o.date_delivery) = strftime('%Y-%m', 'now')
        GROUP BY p.name_product
        ORDER BY total_units_sold DESC
    """)
    # Récupérer les données
    product_sales = cursor.fetchall()
    cursor.execute("""
        SELECT id_product, name_range, name_product FROM products WHERE deleted = 0
        ORDER BY deleted ASC
    """)
    product_no_sales = cursor.fetchall()
    # Fermer la connexion à la base de données
    conn.close()

    # Récupérer les produits qui n'ont pas été vendus
    for x in product_no_sales:
        pnsid = x[0]
        for y in product_sales:
            psid = y[0]
            if pnsid == psid:
                product_no_sales.remove(x) 

    tk.Label(top, text=f"Classement des meilleurs produits par nombre de vente ({month_names[mymouth-1].capitalize() } {myyear})", font=('Arial', 12, 'bold')).pack()
    # Création du Treeview pour afficher les produits et leurs ventes
    tree = ttk.Treeview(top)
    tree['columns'] = ('range', 'product', 'sales_count')
    tree.heading('#0', text='ID')
    tree.heading('range', text='Catégorie du Produit')
    tree.heading('product', text='Nom du Produit')
    tree.heading('sales_count', text='Nombre de Ventes')

    # Insérer les données dans le Treeview
    for id, rg, product, sales_count in product_sales:
        tree.insert('', 'end', text=id, values=(rg, product, sales_count))
    # Ajout des produits non vendus avec nombre de ventes 0
    for id, rg, product in product_no_sales:
        tree.insert('', 'end', text=id, values=(rg, product, 0))

    tree.bind("<Double-1>", product_sales_by_month)  # <Double-1> pour un double clic gauche
    tree.bind("<Return>", product_sales_by_month)   # <Return> pour un touche Entrée
    # Afficher le Treeview
    tree.pack()
    tk.Label(top, text="Double-cliquez sur un élément du tableau (ou Appuyez sur la Touche ENTRÉE) pour voir ses détails.", font=("times new roman",9,"italic"), anchor="se" ).pack(side="top", anchor="ne")
    # Bouton statistique d'évolution des ventes
    tk.Button(top, text="Statistique d'évolution des ventes", font=('Arial', 12, 'bold'), bg="purple", fg="white", command = sales_evolution_statistics).pack()

#--------------------------------------------------------------------------------------------
#------------------------ Graphiques statistique d'évolution des ventes
#--------------------------------------------------------------------------------------------
def sales_evolution_statistics():
    # Connexion à la base de données
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Récupération des identifiants des produits et des ventes par mois
    products_sales = {}
    months = []  # Liste des mois pour l'axe x

    # Requête SQL pour récupérer les mois des commandes
    cursor.execute("SELECT DISTINCT strftime('%Y-%m', date_delivery) AS month FROM orders WHERE state = 1 ORDER BY month")
    result_months = cursor.fetchall()

    for month in result_months:
        months.append(month[0])  # Ajout des mois dans la liste

    # Requête SQL pour récupérer les ventes de chaque produit par mois
    cursor.execute("""
        SELECT p.name_product, strftime('%Y-%m', o.date_delivery) AS month, SUM(c.unit) AS sales_count
        FROM products p
        JOIN contain c ON p.id_product = c.id_product
        JOIN orders o ON c.id_order = o.id_order
        WHERE o.state = 1
        GROUP BY p.name_product, month
        ORDER BY month
    """)

    result_sales = cursor.fetchall()

    for product, month, sales_count in result_sales:
        if product not in products_sales:
            products_sales[product] = {m: 0 for m in months}

        products_sales[product][month] = sales_count

    # Fermeture de la connexion à la base de données
    conn.close()

    # Création du graphique d'évolution des ventes pour chaque produit
    plt.figure(figsize=(10, 6))

    for product, sales_by_month in products_sales.items():
        # Création de listes pour les ventes et les mois correspondants
        sales = [sales_by_month[month] for month in months]

        # Tracé de la courbe linéaire pour chaque produit
        plt.plot(months, sales, label=product)

    # Configuration du graphique
    plt.xlabel('Mois')
    plt.ylabel('Nombre de ventes')
    plt.title('Évolution des ventes par produit')
    plt.legend()
    plt.grid(True)

    # Affichage du graphique
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()

#----------------------------------------------------------------------------------
#----------------------------- FONCTIONS D'ACTUALISATION DES INSIGHTS
#---------------------------------------------------------------------------------
def insights_actualisation():      #---ACTUALISATION DES INSIGHTS
    #-----------------------------------------------------------------------------
    #---------- INITIALISATION DES VARIABLES INSIGHTS
    #-----------------------------------------------------------------------------
    nb_ranges = 0
    nb_products = 0
    nb_customers = 0
    nb_orders = 0
    nb_sell = 0
    nb_sell_cost = 0
    best = ''
    conn = sqlite3.connect(db_path)

    # ---------------------------------------------
    #-------TOTAL DES CATÉGORIES
    # ---------------------------------------------
    cur = conn.cursor()
    select_all_ranges = cur.execute("SELECT * FROM ranges WHERE deleted = 0")
    new_customers = 0
    for row in select_all_ranges:
        nb_ranges += 1
    
    # ---------------------------------------------
    #-------TOTAL DES PRODUITS
    # ---------------------------------------------
    cur = conn.cursor()
    select_all_products = cur.execute("SELECT * FROM products WHERE deleted = 0")
    for row in select_all_products:
        nb_products += 1
    
    # ---------------------------------------------
    #-------TOTAL DES CLIENTS
    # ---------------------------------------------
    cur = conn.cursor()
    select_all_customers = cur.execute("SELECT * FROM customers WHERE deleted = 0")
    for row in select_all_customers:
        nb_customers += 1
    
    # ---------------------------------------------
    #-------- COMMANDES EN COURS
    # ---------------------------------------------
    select_all_orders = cur.execute("SELECT * FROM orders WHERE state = (?)",(0,))
    for row in select_all_orders:
        nb_orders += 1
    
    # ---------------------------------------------
    #-------- PRODUITS VENDUS CE MOIS-CI
    # ---------------------------------------------
    select_all_sell = cur.execute("SELECT id_order, total_cost, date_delivery FROM orders WHERE state = (?)",(1,))
    select_all_sell = select_all_sell.fetchall()
    snc =''
    mo = 0 # mois
    ye = 0 # année
    for row in select_all_sell:
        id_o = int(row[0])
        co_o = int(row[1])
        if row[2]:
            date_object = datetime.strptime(row[2], '%Y-%m-%d %H:%M:%S.%f' if len(row[2]) > 19 else '%Y-%m-%d %H:%M:%S' if len (row[2]) > 10 else '%Y-%m-%d'  )
            mo = date_object.month  # Cela renvoie le mois sous forme d'entier (1 pour janvier, 2 pour février, etc.)    
            ye = date_object.year   # Cela renvoie l'année
            if mo == mymouth and ye == myyear:   #-- Calcul des unite de chaque commande vendue ce mois-ci
                cur = conn.cursor()
                select_count = cur.execute("SELECT SUM(unit) FROM contain WHERE id_order = (?)",(id_o,))
                select_count = select_count.fetchone()
                unit_count = str(select_count[0])
                uc = int(unit_count)           
                nb_sell += uc  #-- Ajout au total vendu ce mois-ci
                nb_sell_cost += co_o #-- Prix total de l'actuel calcul

    # ------------------------------------------------
    #-------------NOUVEAUX CLIENTS OBTENUS CE MOIS-CI
    # -------------------------------------------------
    cur = conn.cursor()
    select_all_customers = cur.execute("SELECT COUNT(id) FROM customers WHERE deleted = 0")
    select_all_customers = select_all_customers.fetchone()
    select_all_customers = str(select_all_customers[0])
    total_cus = int(select_all_customers)
    select_new_customers = cur.execute("SELECT date_in FROM customers WHERE deleted = 0")
    select_new_customers = select_new_customers.fetchall()
    snc =''
    mo = 0 # mois
    ye = 0 # année
    for row in select_new_customers:
        if row[0]:
            date_object = datetime.strptime(row[0], '%Y-%m-%d %H:%M:%S.%f' if len(row[0]) > 19 else '%Y-%m-%d %H:%M:%S' if len (row[0]) > 10 else '%Y-%m-%d' )
            mo = date_object.month  # Cela renvoie le mois sous forme d'entier (1 pour janvier, 2 pour février, etc.) 
            ye = date_object.year   # Cela renvoie l'année
            if mo == mymouth and ye == myyear:
                new_customers += 1

    # ---------------------------------------------
    #----- MEILLEUR PRODUIT DU MOIS
    # ---------------------------------------------   
    pr_unit = 0
    pr_id_ord = []
    pr_id_pr = []
    #------------- LES PRODUITS VENDUS
    select_pr_name1 = cur.execute("SELECT products.id_product, products.name_product, contain.unit, orders.id_order, orders.date_delivery \
                                 FROM products JOIN contain JOIN orders \
                                 ON (products.id_product=contain.id_product AND contain.id_order=orders.id_order) \
                                 WHERE orders.state = (?)\
                                 ",(1,))
    select_pr_name1 = select_pr_name1.fetchall()
    #------------- RECUPÉRATION DES PRODUITS VENDUS CE MOIS-CI
    select_pr_list = []
    mo = 0 # mois
    ye = 0 # année
    for row in select_pr_name1:
        if row[4]:
            date_object = datetime.strptime(row[4], '%Y-%m-%d %H:%M:%S.%f' if len(row[4]) > 19 else '%Y-%m-%d %H:%M:%S' if len (row[4]) > 10 else '%Y-%m-%d' )
            mo = date_object.month  # Cela renvoie le mois sous forme d'entier (1 pour janvier, 2 pour février, etc.)  
            ye = date_object.year   # Cela renvoie l'année
            if mo == mymouth and ye == myyear: 
                select_pr_list.append(row)
                pr_id_pr.append(row[0])
                pr_id_ord.append(row[3])
    #------------- RECHERCHE DU PRODUIT LE PLUS VENDU CE MOIS-CI
    best_pr_id = 0
    best_pr_count = 0
    best_pr_name = ''
    for row in pr_id_pr:
        pr_c=0
        for row2 in select_pr_list:
            if row2[0] == row:
                pr_c += int(row2[2]) #-- COMPTER VENTE produit
        
        if pr_c >= best_pr_count:
            best_pr_id = int(row) #-- ID Meilleur produit
            best_pr_count = pr_c      #-- TOTAL VENTE Meilleur produit
    for row in select_pr_list:
        if row[0] == best_pr_id:
            best_pr_name = str(row[1])
            break

    #----------- Affichage des Insights calculés
    insight_ranges_info['text'] = nb_ranges
    insight_products_info['text'] = nb_products
    insight_customers_info['text'] = nb_customers
    insight_new_order_info['text'] = nb_orders
    insight_new_products_info['text'] = f"{nb_sell} / {nb_sell_cost}"
    insight_new_customers_info['text'] = f"{new_customers} / {total_cus}"
    insight_best_info['text'] = str(best_pr_name)
    insight_best_info2['text'] = str(best_pr_count)+' Vente(s)'
    cur.close()
    conn.close()

    # Faire tourner la fonction à chaque 100 millisecondes
    root.after(100, insights_actualisation)

#-----------------------------------------------------------------------------------------------
#--------------------- FONCTION AFFICHAGE DES ONGLETS (ACCEUIL, PRODUIT, CATÉGORIES, COMMANDES)
#-----------------------------------------------------------------------------------------------
def close_all_toplevels():
    # Fermer tous les Toplevel existants
    for widget in tk.Toplevel.winfo_children(root):
        if isinstance(widget, tk.Toplevel):
            widget.destroy()

def open_tab0():
    tab_control.select(tab0)

def open_tab1():
    tab_control.select(tab1)

def open_tab2():
    tab_control.select(tab2)

def open_tab3():
    tab_control.select(tab3)
    
#----------------------------------------------------------------------------------
#----------------------------- FONCTIONS D'AFFICHAGE ET ÉDITION DES CLIENTS
#---------------------------------------------------------------------------------
def customers_display():        #--- AFFICHAGE DE LA LISTE DES CLIENTS
    # Fermer la barre d'alert
    alert_close()

    #----Vider le tableau
    for x in table.get_children():
        table.delete(x)

    customers_head['bg'] = 'white'
    customers_head['fg'] = 'black'
    orders_head['bg'] = 'blueviolet'
    orders_head['fg'] = 'white'
    products_head['bg'] = 'blueviolet'
    products_head['fg'] = 'white'
    lblImage['image'] = img_file_wait
    lab1['text'] ="Sélectionnez un client et afficher \n ses détails ici. \n\t Double-cliquez sur un client pour plus de détails."
    lab2['text'] =''
    lab3['text'] =''
    lab4['text'] =''
    lab5['text'] =''
    btn_deliver['text'] = ''
    btn_deliver['bg'] = 'black'
    btn_update_button['text'] =''
    btn_update_button['command'] =''
    btn_delete_button['text'] =''
    btn_delete_button['command'] =''
    lblImage.unbind("<Button-1>") # Supprimer la liaison (bind) de lblImage

    search_label['state'] = 'normal'
    search_combo['state'] = 'readonly'
    search_entry['state'] = 'normal'
    #Ajout de la barre de recherche
    search_label['text'] = 'Rechercher un client par '
    search_combo['values'] = ["Nom","Tél", "Email"]
    search_combo.current(0)
    search_entry.bind('<Return>', customers_search)
    search_entry.bind('<KeyRelease>', customers_search) # Liaison de l'événement de relâchement de touche (keyup) à l'entrée

    #Ajout des entêtes
    table.heading(1, text = 'ID')
    table.heading(2, text = 'NOM COMPLET')
    table.heading(3, text = 'TÉLÉPHONE')
    table.heading(4, text = 'EMAIL')
    table.heading(5, text = 'PREMIER COMMANDE')
    table.heading(6, text = 'DERNIERE COMMANDE')
    #Ajout des colonnes
    table.column(1, width = 10)
    table.column(2, width = 150)
    table.column(3, width = 100)
    table.column(4, width = 150)

    #------------------------------------------------------------------------------------------------------------
    #----------AFFICHAGE DE LA LISTE  DES CLIENTS
    #-----------------------------------------------------------------------------------------------------------
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    select = cur.execute("SELECT * FROM customers WHERE deleted = 0")
    for row_customers in select:
        table.insert('', END, value = row_customers)
    conn.close()
    
    #-----------Événement à la selection d'un enregistrement
    table.unbind("<<TreeviewSelect>>") # Supprimer la liaison (bind)
    table.bind('<<TreeviewSelect>>', customers_view)
    btn_deliver['text'] =''
    btn_deliver['state'] ='disabled'
    btn_deliver['bg'] = 'black'
    lbl_deliver['image'] =''
    lbl_deliver['bg'] = 'black'

def customers_view(event):      #--- AFFICHAGE DES DÉTAILS D'UN CLIENT SÉLECTIONNÉ
    details_label['text'] = ''
    selected_item = table.selection()  # Récupérer l'élément sélectionné dans le Treeview

    # Vérifier s'il y a une sélection avant d'essayer d'accéder aux valeurs
    if selected_item:
        idSelect = int(table.item(selected_item)['values'][0])
        nameSelect = table.item(selected_item)['values'][1]
        phoneSelect = table.item(selected_item)['values'][2]
        emailSelect = table.item(selected_item)['values'][3]

        #-----Verifier si photo existe
        file_exists = os.path.exists(customers_img_dir + "/profile_" + str(idSelect) + "." + "jpg")
        if file_exists:
            imgProfile = customers_img_dir + "/profile_" + str(idSelect) + "." + "jpg"
        else:
            imgProfile = default_profile
        
        load = Image.open(imgProfile)
        load.thumbnail((100, 100))
        sphoto = ImageTk.PhotoImage(load)    
        profile[1] = sphoto
        lblImage['image'] = sphoto
        lblImage.place(x=700, y=490, width =100, height =110 )
        lblImage.bind("<Button-1>", lambda event, id=idSelect, name=nameSelect, phone=phoneSelect, email=emailSelect: customers_open_image(id, name, phone, email)) 
        table.bind("<Double-1>", lambda event, id=idSelect, name=nameSelect, phone=phoneSelect, email=emailSelect: customers_open_image(id, name, phone, email)) # <Double-1> pour un double clic gauche
        table.bind("<Return>", lambda event, id=idSelect, name=nameSelect, phone=phoneSelect, email=emailSelect: customers_open_image(id, name, phone, email)) # <Double-1> pour un double clic gauche
        lab1['text'] = "NOM COMPLET :  " + str(nameSelect)
        lab1.place(x=800, y=500)
        lab2['text'] = "TÉLÉPHONE :  " + str(phoneSelect)
        lab2.place(x=800, y=520)
        lab3['text'] = "EMAIL :  " + str(emailSelect)
        lab3.place(x=800, y=540)
        lab4['text'] = ""
        btn_update_button['text'] = 'Modifier' 
        btn_update_button['command'] = lambda: customers_update(int(idSelect))
        btn_update_button.place(x=980, y=565, width=140)
        btn_delete_button['text'] ='Supprimer'
        btn_delete_button['command'] = customers_confirm_delete
        btn_delete_button.place(x=1125, y=565)
        btn_deliver['text'] =''
        btn_deliver['state'] ='disabled'
        lbl_deliver['image'] =''

        # Visualiser les details du clients en même temps sur une petite fenêtre
        #customers_open_image(idSelect, nameSelect, phoneSelect, emailSelect)
    
def customers_confirm_delete(): #--- CONFIRMER LA SUPPRESSION D'UN CLIENT
    nameSelect = table.item(table.selection())['values'][1]
    lab1['text'] = "Supprimer le client \n {0} ?".format(nameSelect)
    lab2['text'] = ''
    lab3['text'] = ''
    lab1['font'] =('Times new roman', 12) 
    btn_delete_button['text'] = "Confirmer"
    btn_delete_button['command'] = customers_delete
    btn_update_button['text'] ="Annuler"
    btn_update_button['command'] = customers_cancel_delete

def customers_delete():         #--- SUPPRESSION D'UN CLIENT
    # Fermer tous les Toplevel existants
    for widget in tk.Toplevel.winfo_children(root):
        if isinstance(widget, tk.Toplevel):
            widget.destroy()

    idSelect = int(table.item(table.selection())['values'][0])
    nameSelect = table.item(table.selection())['values'][1]
    try:
        conn = sqlite3.connect(db_path)
        cur = conn.cursor()
        delete = cur.execute("UPDATE customers SET deleted = 1 WHERE id = {} ".format(idSelect))
        conn.commit()
        conn.close()
        imgProfile = customers_img_dir + "/profile_" + str(idSelect) + "." + "jpg"
        if os.path.exists(imgProfile):
            os.remove(imgProfile)
        table.delete(table.selection())
        alert_msg['text'] = "Dernière action : Le client " + str(nameSelect) + " a été supprimé..."
        alert_msg['bg'] = bg_success
        close_alert['image'] = close_ico
        print("\a")
        lblImage['image'] = img_file_wait
        lab1['text'] ="Le client " + str(nameSelect) + " a été supprimé..."
        lab2['text'] =''
        lab3['text'] =''
        lab4['text'] =''
        lab5['text'] =''
        btn_update_button['text'] =''
        btn_update_button['command'] =''
        btn_delete_button['text'] =''
        btn_delete_button['command'] =''
        customers_display()  #----ACTUALISATION
    except:
        lab1['text'] ="Erreur de suppression du client. \n Vérifier s'il n'y a pas de commande(s) associé à ce client."

def customers_cancel_delete():  #--- ANNULER LA SUPPRESSION D'UN CLIENT
    lab1['text'] = "NOM COMPLET :  " + str(table.item(table.selection())['values'][1] )
    lab2['text'] = "TÉLÉPHONE :  " + str(table.item(table.selection())['values'][2])
    lab3['text'] = "EMAIL :  " + str(table.item(table.selection())['values'][3])
    btn_delete_button['text'] ='Supprimer'
    btn_delete_button['command'] = customers_confirm_delete
    btn_update_button['text'] ='Modifier'
    
#--- CONFIRMER LA MISE À JOUR D'UN CLIENT
def customers_update(idCustomer):
    # Fermer tous les Toplevel existants
    for widget in tk.Toplevel.winfo_children(root):
        if isinstance(widget, tk.Toplevel):
            widget.destroy()

    def customer_modify_infos():
        # Récupérer les valeurs des champs Entry
        new_values = []

        for entry in entries:
            if isinstance(entry, tk.Entry):
                new_values.append(entry.get())
            elif isinstance(entry, tk.OptionMenu):
                selected_value = entry.cget('text')
                new_values.append(selected_value)

        name_customer = new_values[0].strip()
        phone = new_values[1].strip()
        email = new_values[2].strip()

        # Vérifier si le nom du produit n'est pas vide
        if name_customer.strip() == "":
            MessageBox.showerror("Erreur", "Veuillez saisir le nom du produit")
        # Vérifier si le numéro de téléphone est un entier s'il n'est pas vide
        elif phone != "" and not phone.isdigit():
            MessageBox.showerror("Erreur", "Le numéro de téléphone doit être un entier")
        # Vérifier si l'email est valide s'il n'est pas vide
        elif email != "" and not validate_email(email.strip()):
            MessageBox.showerror("Erreur", "Veuillez saisir une adresse e-mail valide")
        # Enregistrer les valeurs dans la base de données
        else:
            phone = None if phone.strip() == '' else phone.strip() 
            # Connexion à la base de données
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()

            # Vérifier si le numéro de téléphone appartient déjà à un autre client
            cursor.execute("SELECT id, name FROM customers WHERE phone = ? AND phone != ? AND id != ?", (phone, None, idCustomer))
            existing_customer_phone = cursor.fetchone()
            phone_exist = existing_customer_phone is not None

            # Vérifier si l'e-mail appartient déjà à un autre client
            cursor.execute("SELECT id, name FROM customers WHERE email = ? AND email != ? AND id != ?", (email, '', idCustomer))
            existing_customer_email = cursor.fetchone()
            email_exist = existing_customer_email is not None
            existing_customer_email_name = existing_customer_email[1] if existing_customer_email else None

            # Requête SQL pour mettre à jour les informations du client
            update_query = "UPDATE customers SET name = ?"
            
            # Ajouter le numéro de téléphone à la requête s'il n'existe pas déjà
            if not phone_exist:
                update_query += ", phone = ?"

            # Ajouter l'e-mail à la requête s'il n'existe pas déjà
            if not email_exist:
                update_query += ", email = ?"

            update_query += " WHERE id = ?"

            try:
                err_msg = ''
                if not phone_exist and not email_exist:
                    # Exécution de la requête SQL avec les nouvelles valeurs
                    cursor.execute(update_query, (name_customer.title(), phone, email, idCustomer))
                elif not phone_exist and email_exist:
                    cursor.execute(update_query, (name_customer, phone, idCustomer))
                    existing_customer_email_name = existing_customer_email[1] if existing_customer_email else ''
                    err_msg = f"\n .Cette e-mail est déjà enregistré avec le client {existing_customer_email_name} "
                elif phone_exist and not email_exist:
                    cursor.execute(update_query, (name_customer, email, idCustomer))
                    existing_customer_phone_name = existing_customer_phone[1] if existing_customer_phone else None
                    err_msg = f"\n . Ce numéro de téléphone est déjà enregistré avec le client {existing_customer_phone_name} "
                else:
                    cursor.execute(update_query, (name_customer, idCustomer))

                # Validation des changements en commitant la transaction
                conn.commit()
                MessageBox.showinfo("Succès", f"Changements enregistrés avec succès {err_msg}")

            except sqlite3.Error as e:
                MessageBox.showerror("Erreur", f"Erreur lors de la mise à jour : {e}")

            finally:
                # Fermeture de la connexion à la base de données
                conn.close()
        # Actualiser les affichage
        customers_display()
        customers_update(idCustomer)

    def customer_modify_image():
        # Ouvrir une boîte de dialogue pour sélectionner un fichier image
        file_path = filedialog.askopenfilename(filetypes=[("Image files", "*.png; *.jpg; *.jpeg")])

        # Vérifier si un fichier a été sélectionné
        if file_path:
            # Convertir l'image en format .jpg et enregistrer dans le répertoire spécifié
            img = Image.open(file_path)
            img = img.convert("RGB")  # Convertir l'image en format RGB
            new_file_path = customers_img_dir + "/profile_{0}.jpg".format(idCustomer)  # Chemin du fichier de destination
            img.save(new_file_path, "PNG")

            # Mettre à jour l'image affichée sur le Frame gauche
            img_label.configure(image=None)  # Effacer l'image précédente
            new_image = Image.open(new_file_path)
            new_image.thumbnail((200, 200))  # Redimensionner l'image si nécessaire
            updated_photo = ImageTk.PhotoImage(new_image)
            img_label.configure(image=updated_photo)
            img_label.image = updated_photo  # Garder une référence pour éviter la suppression par le garbage collector

            # Actualiser l'affichage des produits et actualiser la fenêtre
            customers_display()
            customers_update(idCustomer)

    # Création du Toplevel pour la mise à jour des clients
    update_window = tk.Toplevel()
    update_window.title("Modifier les informations du client")
    # Positionner le Toplevel sur la haut/gauche de l'écran
    window_width = update_window.winfo_reqwidth()
    window_height = update_window.winfo_reqheight()
    screen_width = update_window.winfo_screenwidth()
    screen_height = update_window.winfo_screenheight()
    x_coordinate = 0  # Position sur la gauche de l'écran
    y_coordinate = 0  # Position en haut de l'écran
    # Positionner le Toplevel
    update_window.geometry(f"+{x_coordinate}+{y_coordinate}")
    # Mettre à jour les modifications d'affichage
    update_window.update_idletasks()

    # Frame gauche pour l'image et le bouton Modifier
    left_frame = tk.Frame(update_window)
    left_frame.pack(side=tk.LEFT, padx=10, pady=10)

    # Frame droite pour le formulaire
    right_frame = tk.Frame(update_window)
    right_frame.pack(side=tk.RIGHT, padx=10, pady=10)

    # Image et bouton Modifier dans le Frame gauche
    imgProfile = customers_img_dir + "/profile_" + str(idCustomer) + ".jpg"
    if os.path.exists(imgProfile):
        img_path = imgProfile
    else:
        img_path = default_profile

    img = Image.open(img_path)
    img.thumbnail((200, 200))
    img_photo = ImageTk.PhotoImage(img)
    img_label = tk.Label(left_frame, image=img_photo)
    img_label.image = img_photo  # Conserver une référence à l'objet ImageTk.PhotoImage
    img_label.pack()
    modify_button = tk.Button(left_frame, text="Modifier", command=customer_modify_image)
    modify_button.pack()

    # Formulaire avec les champs Entry dans le Frame droite
    customer_info_labels = ["Nom:", "Téléphone:", "Email:"]
    # Récupérer les valeurs depuis la base de données
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT name, phone, email FROM customers WHERE id = ?", (idCustomer,))
    customer_info_values = cursor.fetchone()
    customer_info_values = list(customer_info_values)
    conn.close()

    entries = []  # Liste pour stocker les champs Entry
    for i in range(len(customer_info_labels)):
        label = tk.Label(right_frame, text=customer_info_labels[i])
        label.grid(row=i, column=0, sticky="w", padx=5, pady=5)

        entry = Entry(right_frame)
        entry.grid(row=i, column=1, padx=5, pady=5)
        entry.insert(tk.END, customer_info_values[i] if customer_info_values[i] else "")  # Valeur par défaut pour les champs Entry
        entries.append(entry)

    # Bouton pour enregistrer les modifications
    save_button = tk.Button(right_frame, text="Enregistrer", bg="blue", fg="white", command=customer_modify_infos)
    save_button.grid(row=len(customer_info_labels), column=1, padx=5, pady=5)


def customers_search(event):    #--- RECHERCHER UN CLIENT
    if search_combo.get() == 'Nom':
        for x in table.get_children():
            table.delete(x)
        name = search_entry.get()
        conn = sqlite3.connect(db_path)
        cur = conn.cursor()
        name_like = name+'%'
        select = cur.execute('SELECT * FROM customers WHERE name LIKE (?) AND deleted = 0', (name_like,))
        conn.commit()
        for row in select:
            table.insert('', END, values = row)
        cur.close()
        conn.close()
    elif search_combo.get() == 'Tél':
        for x in table.get_children():
            table.delete(x)
        phone = search_entry.get()
        conn = sqlite3.connect(db_path)
        cur = conn.cursor()
        phone_like = phone+'%'
        select = cur.execute('SELECT * FROM customers WHERE phone LIKE (?) AND deleted = 0', (phone_like,))
        conn.commit()
        print(select)
        for row in select:
            table.insert('', END, values = row)
        cur.close()
        conn.close()
    elif search_combo.get() == 'Email':
        for x in table.get_children():
            table.delete(x)
        email = search_entry.get()
        conn = sqlite3.connect(db_path)
        cur = conn.cursor()
        email_like = email+'%'
        select = cur.execute('SELECT * FROM customers WHERE email LIKE (?) AND deleted = 0', (email_like,))
        conn.commit()
        print(select)
        for row in select:
            table.insert('', END, values = row)
        cur.close()
        conn.close()

def customers_open_image(idSelect, nameSelect, phoneSelect, emailSelect):
    # Maintenant, vous avez accès à idSelect, nameSelect, phoneSelect, emailSelect ici pour utiliser ces informations dans cette fonction
    # Vous pouvez utiliser ces variables pour afficher les informations du client dans la fenêtre topLevel

    # Fermer tous les Toplevel existants
    for widget in tk.Toplevel.winfo_children(root):
        if isinstance(widget, tk.Toplevel):
            widget.destroy()

    # Fenêtre d'affichage des informations :
    top_level = tk.Toplevel()
    top_level.title("Informations du client")

    # Définir la taille fixe du Toplevel
    top_level.geometry("500x300")
    #top_level.resizable(False,False )
    # Positionner le Toplevel sur la haut/gauche de l'écran
    window_width = top_level.winfo_reqwidth()
    window_height = top_level.winfo_reqheight()
    screen_width = top_level.winfo_screenwidth()
    screen_height = top_level.winfo_screenheight()
    x_coordinate = 0  # Position sur la gauche de l'écran
    y_coordinate = 0  # Position en haut de l'écran
    # Positionner le Toplevel
    top_level.geometry(f"+{x_coordinate}+{y_coordinate}")
    # Mettre à jour les modifications d'affichage
    top_level.update_idletasks()

    # Création des blocs de Frame pour afficher les informations
    left_frame = tk.Frame(top_level)
    left_frame.pack(side=tk.LEFT, padx=10, pady=10)

    right_frame = tk.Frame(top_level)
    right_frame.pack(side=tk.LEFT, padx=10, pady=10)

    # Partie gauche (Image)
    file_exists = os.path.exists(customers_img_dir + "/profile_" + str(idSelect) + ".jpg")
    if file_exists:
        imgProfile = customers_img_dir + "/profile_" + str(idSelect) + ".jpg"
    else:
        imgProfile = default_profile
    
    load = Image.open(imgProfile)
    load.thumbnail((200, 200))
    sphoto = ImageTk.PhotoImage(load)
    
    # Création d'un Label pour afficher l'image
    image_label = tk.Label(left_frame, image=sphoto)
    image_label.image = sphoto  # Gardez une référence à l'image pour éviter qu'elle ne soit effacée par le garbage collector
    image_label.pack()

    # Partie droite (Infos)
    # Afficher les informations du client dans des colonnes
    tk.Label(right_frame, text="Nom:").grid(row=0, column=0, sticky="w")
    tk.Label(right_frame, text=nameSelect).grid(row=0, column=1, sticky="w")

    tk.Label(right_frame, text="Téléphone:").grid(row=1, column=0, sticky="w")
    tk.Label(right_frame, text=phoneSelect).grid(row=1, column=1, sticky="w")

    tk.Label(right_frame, text="Email:").grid(row=2, column=0, sticky="w")
    tk.Label(right_frame, text=emailSelect).grid(row=2, column=1, sticky="w")

    # Afficher la liste des produits préférés et leurs totaux de commande pour ce client
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    query = """
        SELECT products.name_product, SUM(contain.unit) AS total_commande
        FROM customers
        JOIN orders ON customers.id = orders.id_customer
        JOIN contain ON orders.id_order = contain.id_order
        JOIN products ON contain.id_product = products.id_product
        WHERE customers.id = ?
        GROUP BY products.name_product
        ORDER BY total_commande DESC
    """
    
    cur.execute(query, (idSelect,))
    result = cur.fetchall()

    # Affichage des produits préférés et leurs totaux de commande
    row = 4  # Ligne à partir de laquelle les produits seront affichés
    tk.Label(right_frame, text="Produits Préférés", font=("Arial", 12, "bold")).grid(row=row, column=0, columnspan=2, pady=5)
    row += 1
    # Création du Treeview dans right_frame avec deux colonnes
    tree = ttk.Treeview(right_frame, columns=('Achats',), height=10)
    tree.column('#0', width=100, anchor='w')  # Largeur de la colonne 'Produit' à 100 pixels
    tree.column('#1', width=100, anchor='w')  # Largeur de la colonne 'Total Commande' à 100 pixels
    tree.grid(row=row, column=0, columnspan=2)  # Colonnes étendues pour remplir l'espace

    # En-têtes du tableau
    tree.heading('#0', text='Produit')
    tree.heading('#1', text='Quantité achatée', anchor='w')

    # Affichage des produits préférés dans le Treeview
    for product, total_commande in result:
        tree.insert('', 'end', text=f"{product}", values=(f"{total_commande}",))


    conn.close()


#----------------------------------------------------------------------------------
#----------------------------- FONCTIONS D'AFFICHAGE ET ÉDITION DES PRODUITS
#---------------------------------------------------------------------------------
def products_display():         #--- AFFICHAGE DE LA LISTE DES PRODUITS
    #----Vider le tableau
    for x in table.get_children():
        table.delete(x)

    lblImage['image'] = img_file_wait
    lab1['text'] ="Sélectionnez un produit et afficher \n ses détails ici. \n\t Double-cliquez sur un produit pour plus de détails."
    customers_head['bg'] = 'blueviolet'
    customers_head['fg'] = 'white'
    orders_head['bg'] = 'blueviolet'
    orders_head['fg'] = 'white'
    products_head['bg'] = 'white'
    products_head['fg'] = 'black'
    lab2['text'] =''
    lab3['text'] =''
    lab4['text'] =''
    lab5['text'] =''
    btn_deliver['text'] = ''
    btn_deliver['bg'] = 'black'
    btn_update_button['text'] =''
    btn_update_button['command'] =''
    btn_delete_button['text'] =''
    btn_delete_button['command'] =''
    lblImage.unbind("<Button-1>") # Supprimer la liaison (bind) de lblImage

    search_label['state'] = 'normal'
    search_combo['state'] = 'readonly'
    search_entry['state'] = 'normal'
    #Ajout des entêtes
    search_label['text'] = 'Rechercher un produit par '
    search_combo['values'] = ["Nom","Catégorie"]
    search_combo.current(0)
    search_entry.bind('<Return>', products_search)
    search_entry.bind('<KeyRelease>', products_search)  
    table.heading(1, text = 'ID')
    table.heading(2, text = 'NOM PRODUIT')
    table.heading(3, text = 'CATÉGORIE')
    table.heading(4, text = 'PRIX')
    table.heading(5, text = 'STOCK')
    table.heading(6, text = 'DATE DE STOCK')
    #Ajout des colonnes
    table.column(1, width = 10)
    table.column(2, width = 130)
    table.column(3, width = 130)
    table.column(4, width = 50)
    table.column(5, width = 50)
    table.column(6, width = 120)
    #AFFICHAGE DE LA LISTE  DES CLIENTS
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    select = cur.execute("SELECT * FROM products WHERE deleted = 0")
    for row_products in select:
        table.insert('', END, value = row_products)
    conn.close()
    #-----------Événement à la selection d'un enregistrement
    table.unbind("<<TreeviewSelect>>") # Supprimer la liaison (bind)
    table.bind('<<TreeviewSelect>>', products_view)
    btn_deliver['text'] =''
    btn_deliver['bg'] = 'black'
    btn_deliver['state'] ='disabled'
    lbl_deliver['image'] =''
    lbl_deliver['bg'] = 'black'

def products_view(event):       #--- AFFICHAGE DES DÉTAILS D'UN PRODUIT SÉLECTIONNÉ
    details_label['text'] = ''
    
    selected_item = table.selection()  # Récupérer l'élément sélectionné dans le Treeview

    # Vérifier s'il y a une sélection avant d'essayer d'accéder aux valeurs
    if selected_item:
        id = int(table.item(selected_item)['values'][0])
        name = table.item(selected_item)['values'][1]
        range = table.item(selected_item)['values'][2]
        cost = table.item(selected_item)['values'][3]

        file = products_img_dir + "/product_{0}.jpg".format(id)
        file_exists = os.path.exists(file)
        if file_exists:
            imgProduct = file
        else:
            imgProduct = default_product
        
        load = Image.open(imgProduct)
        load.thumbnail((100, 100))
        sphoto = ImageTk.PhotoImage(load)    
        profile[1] = sphoto
        lblImage['image'] = sphoto
        lblImage.place(x=700, y=490, width =100, height =110 )
        lblImage.bind("<Button-1>", lambda event, idSelect=id, nameSelect=name, rangeSelect=range, costSelect=cost: products_open_image(idSelect, nameSelect, rangeSelect, costSelect))
        table.bind("<Double-1>", lambda event, idSelect=id, nameSelect=name, rangeSelect=range, costSelect=cost: products_open_image(idSelect, nameSelect, rangeSelect, costSelect))
        table.bind("<Return>", lambda event, idSelect=id, nameSelect=name, rangeSelect=range, costSelect=cost: products_open_image(idSelect, nameSelect, rangeSelect, costSelect))
        lab1['text'] = "NOM PRODUIT:  " + str(name)
        lab1.place(x=800, y=500)
        lab2['text'] = "CATÉGORIE:  " + str(range)
        lab2.place(x=800, y=520)
        lab3['text'] = "PRIX PAR UNITÉ :  " + str(cost)
        lab3.place(x=800, y=540)
        btn_update_button['text'] = 'Modifier' 
        btn_update_button['command'] = lambda: products_update(id)
        btn_update_button.place(x=980, y=565, width=140)
        btn_delete_button['text'] ='Supprimer'
        btn_delete_button['command'] = products_confirm_delete
        btn_delete_button.place(x=1125, y=565)
        
        # Visualiser les details de la commande en même temps sur une petite fenêtre
        #products_open_image(id, name, range, cost)

def products_delete():          #--- SUPPRESSION D'UN PRODUIT
    # Fermer tous les Toplevel existants
    for widget in tk.Toplevel.winfo_children(root):
        if isinstance(widget, tk.Toplevel):
            widget.destroy()

    idSelect = int(table.item(table.selection())['values'][0])
    nameSelect = table.item(table.selection())['values'][1]
    try:
        conn = sqlite3.connect(db_path)
        cur = conn.cursor()
        delete = cur.execute("UPDATE products SET deleted = 1, unit = 0 WHERE id_product = {} ".format(idSelect))
        conn.commit()
        conn.close()
        imgProduct = products_img_dir + "/product_" + str(idSelect) + "." + "jpg"
        if os.path.exists(imgProduct):
            os.remove(imgProduct)

        table.delete(table.selection())
        alert_msg['text'] = "Dernière action : Le produit " + str(nameSelect) + " a été supprimé..."
        alert_msg['bg'] = bg_success
        close_alert['image'] = close_ico
        print("\a")
        lblImage['image'] = img_file_wait
        lab1['text'] ="Le produit " + str(nameSelect) + " a été supprimé..."
        lab2['text'] =''
        lab3['text'] =''
        lab4['text'] =''
        lab5['text'] =''
        btn_update_button['text'] =''
        btn_update_button['command'] =''
        btn_delete_button['text'] =''
        btn_delete_button['command'] =''
        products_display()
    except:
        lab1['text'] ="Erreur de suppression du produit.\n Vérifier si le produit n'est pas en dans les commandes.\n Pour pouvoir supprimer un produit commandé ,vous devez supprimer les commandes associées à ce produit."

def products_confirm_delete():  #--- CONFIRMER LA SUPPRESSION D'UN PRODUIT
    nameSelect = table.item(table.selection())['values'][1]
    units = table.item(table.selection())['values'][4]
    lab1['text'] = "Supprimer le produit {0} ?".format(nameSelect)
    lab1['font'] = ('Times new roman', 12)
    lab2['text'] =''
    lab3['text'] =''
    lab4['text'] =''
    lab5['text'] =''
    btn_delete_button['text'] = "Confirmer"
    btn_delete_button['command'] = products_delete
    btn_update_button['text'] ="Annuler"
    btn_update_button['command'] = products_cancel_delete

def products_cancel_delete():   #--- ANNULER LA SUPPRESSION D'UN PRODUIT
    lab1['text'] = "NOM PRODUIT:  " + str(table.item(table.selection())['values'][1])
    lab2['text'] ="CATÉGORIE:  " + str(table.item(table.selection())['values'][2])
    lab3['text'] ="PRIX:  " + str(table.item(table.selection())['values'][3])
    lab4['text'] =''
    lab5['text'] =''
    btn_delete_button['text'] = "Supprimer"
    btn_delete_button['command'] = products_confirm_delete
    btn_update_button['text'] ="Modifier"

def products_update(idProduct):
    # Fermer tous les Toplevel existants
    for widget in tk.Toplevel.winfo_children(root):
        if isinstance(widget, tk.Toplevel):
            widget.destroy()

    # Enregistrer Mise à jour produit
    def product_modify_infos():
        new_values = []

        for entry in entries:
            if isinstance(entry, tk.Entry):
                new_values.append(entry.get())
            elif isinstance(entry, tk.OptionMenu):
                selected_value = entry.cget('text')
                new_values.append(selected_value)

        name_product = new_values[0]
        name_range = new_values[1].strip()
        cost = new_values[2].strip()
        unit = new_values[3].strip()

        # Connexion à la base de données
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        # Vérification si le nom du produit existe déjà
        cursor.execute("SELECT name_product, name_range FROM products WHERE LOWER(name_product) = ?", (name_product.lower(),))
        existing_product = cursor.fetchone()
        conn.close()

        if existing_product and existing_product[1] != name_range and existing_product[1] is not None:
            # Le nom du produit existe déjà et est associé à une catégorie différente
            MessageBox.showinfo("Attention", f"Le nom du produit existe déjà et est associé à la catégorie {str(existing_product[1])}.")
        # Vérification des champs vides et du format numérique du prix
        elif not all(new_values[:3]) or new_values[0].strip() == '':
            MessageBox.showinfo("Attention", "Veuillez remplir tous les champs.")
        elif not cost.isdigit():
            MessageBox.showinfo("Attention", "Le prix doit être un nombre entier.")
        else:
            # Insertion dans la base de données si les conditions sont remplies
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()

            cursor.execute("UPDATE products SET name_product=?, name_range=?, cost=?, unit=? WHERE id_product=?",
                        (name_product.capitalize(), name_range, cost, unit, idProduct))
            conn.commit()
            conn.close()
            MessageBox.showinfo("Succès", "Changements enregistrés avec succès.")

            # Actualiser l'affichage des produits et actualiser la fenêtre
            products_display()
            products_update(idProduct)

    def product_modify_image():
        # Ouvrir une boîte de dialogue pour sélectionner un fichier image
        file_path = filedialog.askopenfilename(filetypes=[("Image files", "*.png; *.jpg; *.jpeg")])

        # Vérifier si un fichier a été sélectionné
        if file_path:
            # Convertir l'image en format .jpg et enregistrer dans le répertoire spécifié
            img = Image.open(file_path)
            img = img.convert("RGB")  # Convertir l'image en format RGB
            new_file_path = products_img_dir + "/product_{0}.jpg".format(idProduct)  # Chemin du fichier de destination
            img.save(new_file_path, "JPEG")

            # Mettre à jour l'image affichée sur le Frame gauche
            image_label.configure(image=None)  # Effacer l'image précédente
            new_image = Image.open(new_file_path)
            new_image.thumbnail((200, 200))  # Redimensionner l'image si nécessaire
            updated_photo = ImageTk.PhotoImage(new_image)
            image_label.configure(image=updated_photo)
            image_label.image = updated_photo  # Garder une référence pour éviter la suppression par le garbage collector

            # Actualiser l'affichage des produits et actualiser la fenêtre
            products_display()
            products_update(idProduct)

    # Fonction pour récupérer les informations du produit depuis la base de données
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT name_product, name_range, cost, unit FROM products WHERE id_product = ?", (idProduct,))
    product_info = cursor.fetchone()
    conn.close()

    if product_info:
        # Création du Toplevel pour afficher les informations du produit
        product_popup = tk.Toplevel()
        product_popup.title("Modifier les informations du produit")
        # Positionner le Toplevel sur la haut/gauche de l'écran
        window_width = product_popup.winfo_reqwidth()
        window_height = product_popup.winfo_reqheight()
        screen_width = product_popup.winfo_screenwidth()
        screen_height = product_popup.winfo_screenheight()
        x_coordinate = 0  # Position sur la gauche de l'écran
        y_coordinate = 0  # Position en haut de l'écran
        # Positionner le Toplevel
        product_popup.geometry(f"+{x_coordinate}+{y_coordinate}")
        # Mettre à jour les modifications d'affichage
        product_popup.update_idletasks()

        # Récupération des informations du produit depuis la base de données
        name_product, name_range, cost, unit = product_info

        # Récupération de toutes les catégories existantes depuis la base de données
        conn_ranges = sqlite3.connect(db_path)
        cursor_ranges = conn_ranges.cursor()
        cursor_ranges.execute("SELECT name_range FROM ranges WHERE deleted = 0 ORDER BY name_range ASC")
        ranges = cursor_ranges.fetchall()
        conn_ranges.close()

        # PATH de l'image du produit
        img_path = f"{products_img_dir}/product_{idProduct}.jpg"
        if os.path.exists(img_path):
            img_path = img_path
        else:
            img_path = default_product

        # Frame pour l'affichage de l'image et le bouton "Modifier"
        left_frame = tk.Frame(product_popup)
        left_frame.pack(side=tk.LEFT, padx=10, pady=10)

        # Affichage de l'image du produit
        product_image = Image.open(img_path)
        product_image.thumbnail((200, 200))
        product_photo = ImageTk.PhotoImage(product_image)
        image_label = tk.Label(left_frame, image=product_photo)
        image_label.image = product_photo
        image_label.pack()

        # Bouton "Modifier" pour l'image du produit
        modify_button = tk.Button(left_frame, text="Modifier", width=20)
        modify_button.pack()

        # Frame pour le formulaire de modification des informations du produit
        form_frame = tk.Frame(product_popup)
        form_frame.pack(side=tk.RIGHT, padx=10, pady=10)

        product_info_labels = ["Nom du produit:", "Catégorie:", "Coût:", "Quantité:"]
        product_data = [name_product, name_range, cost, unit]
        entries = []  # Pour stocker les champs de saisie

        for i in range(len(product_info_labels)):
            label = tk.Label(form_frame, text=product_info_labels[i])
            label.grid(row=i, column=0, sticky="w", padx=5, pady=5)
            if i == 1:  # Si c'est le champ Catégorie
                # Création de l'OptionMenu pour la catégorie
                range_options = [r[0] for r in ranges]  # Récupération des catégories
                selected_range = tk.StringVar(product_popup)
                selected_range.set(name_range)  # Sélection par défaut
                range_menu = tk.OptionMenu(form_frame, selected_range, *range_options)
                range_menu.grid(row=i, column=1, sticky="w", padx=5, pady=5)
                entries.append(range_menu)
            elif i == 3:  # Si c'est le champ Quantité
                # Création de la Combobox pour la quantité
                quantity_values = list(range(1, 101))  # Liste de 1 à 100
                selected_quantity = ttk.Combobox(form_frame, values=quantity_values, state="readonly")
                selected_quantity.set(unit)  # Sélection par défaut
                selected_quantity.grid(row=i, column=1, sticky="w", padx=5, pady=5)
                entries.append(selected_quantity)
            else:
                entry = tk.Entry(form_frame)
                entry.insert(0, str(product_data[i]))  # Pré-remplissage avec les données existantes
                entry.grid(row=i, column=1, sticky="w", padx=5, pady=5)
                entries.append(entry)

        # Bouton pour enregistrer les modifications
        save_button = tk.Button(form_frame, text="Enregistrer", bg="blue", fg="white", width=30)
        save_button.grid(row=len(product_info_labels) + 1, column=0, columnspan=2, padx=5, pady=5)

        # Ajout des commandes des boutons
        modify_button['command'] = product_modify_image
        save_button['command'] = product_modify_infos

def products_search(event):     #--- RECHERCHER UN PRODUIT
    #-------RECHERCHER PRODUIT PAR NOM
    if search_combo.get() == 'Nom':
        for x in table.get_children():
            table.delete(x)
        name = search_entry.get()
        conn = sqlite3.connect(db_path)
        cur = conn.cursor()
        name_like = name+'%'
        select = cur.execute('SELECT * FROM products WHERE name_product LIKE (?) AND deleted = 0', (name_like,))
        conn.commit()
        for row in select:
            table.insert('', END, values = row)
        cur.close()
        conn.close()
    #-------RECHERCHER PRODUIT PAR CATÉGORIE
    if search_combo.get() == 'Catégorie':
        for x in table.get_children():
            table.delete(x)
        category = search_entry.get()
        conn = sqlite3.connect(db_path)
        cur = conn.cursor()
        category_like = category+'%'
        select = cur.execute('SELECT * FROM products WHERE name_range LIKE (?) AND deleted = 0', (category_like,))
        conn.commit()
        for row in select:
            table.insert('', END, values = row)
        cur.close()
        conn.close()


def products_open_image(idSelect, nameSelect, rangeSelect, costSelect):
    # Fermer tous les Toplevel existants
    for widget in tk.Toplevel.winfo_children(root):
        if isinstance(widget, tk.Toplevel):
            widget.destroy()

    # Fonction pour créer et afficher le graphique dans la fenêtre principale
    def product_plot():
        # Création du tracé
        fig, ax = plt.subplots()
        ax.bar(months, sales)  # Ajustez la largeur des barres en modifiant la valeur de 'width' (par exemple, 0.5)
        ax.set_xlabel('Mois')
        ax.set_ylabel('Ventes')
        ax.set_title("Statistiques des ventes par mois")

        # Affichage du graphique dans la fenêtre principale
        plt.show()

    top_level = tk.Toplevel()
    top_level.title("Détails du produit")

    # Définir la taille fixe du Toplevel
    top_level.geometry("500x300")
    #top_level.resizable(False,False )
    # Positionner le Toplevel sur la haut/gauche de l'écran
    window_width = top_level.winfo_reqwidth()
    window_height = top_level.winfo_reqheight()
    screen_width = top_level.winfo_screenwidth()
    screen_height = top_level.winfo_screenheight()
    x_coordinate = 0  # Position sur la gauche de l'écran
    y_coordinate = 0  # Position en haut de l'écran
    # Positionner le Toplevel
    top_level.geometry(f"+{x_coordinate}+{y_coordinate}")
    # Mettre à jour les modifications d'affichage
    top_level.update_idletasks()

    left_frame = tk.Frame(top_level)
    left_frame.pack(side=tk.LEFT, padx=10, pady=10)

    right_frame = tk.Frame(top_level)
    right_frame.pack(side=tk.LEFT, padx=10, pady=10)

    # Affichage de l'image du produit
    imgProduct = products_img_dir + "/product_{0}.jpg".format(idSelect)
    if os.path.exists(imgProduct):
        img_path = imgProduct
    else:
        img_path = default_product
    img = Image.open(img_path)
    img.thumbnail((200, 200))
    img_photo = ImageTk.PhotoImage(img)
    img_label = tk.Label(left_frame, image=img_photo)
    img_label.image = img_photo  # Conserver une référence à l'objet ImageTk.PhotoImage
    img_label.pack()
    btn_plot = tk.Button(left_frame, text="Statistique des ventes", font=("Arial", 12, "bold"), command=product_plot).pack()  # Espace pour la mise en forme

    # Affichage des informations du produit
    tk.Label(right_frame, text="Nom:").grid(row=0, column=0, sticky="w")
    tk.Label(right_frame, text=nameSelect).grid(row=0, column=1, sticky="w")
    tk.Label(right_frame, text="Catégorie:").grid(row=1, column=0, sticky="w")
    tk.Label(right_frame, text=rangeSelect).grid(row=1, column=1, sticky="w")
    tk.Label(right_frame, text="Coût:").grid(row=2, column=0, sticky="w")
    tk.Label(right_frame, text=costSelect).grid(row=2, column=1, sticky="w")

    # Calcul des chiffres d'affaires (ventes par mois)
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    query = """
        SELECT strftime('%Y-%m', orders.date_delivery) AS annee_mois, SUM(contain.unit) AS ventes
        FROM orders
        JOIN contain ON orders.id_order = contain.id_order
        WHERE contain.id_product = ? AND orders.state = 1
        GROUP BY strftime('%Y-%m', orders.date_delivery)
        ORDER BY annee_mois DESC
    """
    cur.execute(query, (idSelect,))
    sales_by_month = cur.fetchall()

    # Affichage des chiffres d'affaires par mois
    tk.Label(right_frame, text="Nombre de ventes par mois", font=("Arial", 12, "bold")).grid(row=4, column=0, columnspan=2, pady=5)
    row = 5  # Ligne à partir de laquelle les ventes par mois seront affichées
    
    # Création du Treeview dans right_frame avec deux colonnes et une hauteur maximale de 10 lignes
    tree = ttk.Treeview(right_frame, columns=('Ventes',), height=10)
    tree.column('#0', width=100, anchor='w')  # Largeur de la colonne 'Mois' à 100 pixels
    tree.column('#1', width=100, anchor='w')  # Largeur de la colonne 'Ventes' à 100 pixels
    tree.grid(row=row, column=0, columnspan=2)  # Colonnes étendues pour remplir l'espace
    # En-têtes du tableau
    tree.heading('#0', text='Mois')
    tree.heading('#1', text='Nombre de ventes', anchor='w')
    # Récupération des valeurs pour le graphique
    months = []
    sales = []
    # Affichage des données dans le Treeview
    for i, (year_month, sales_value) in enumerate(sales_by_month):
        tree.insert('', 'end', text=f'{year_month}', values=(sales_value,))
        months.append(year_month)
        sales.append(sales_value)
    conn.close()

#-----------------------------------------------------------------------------------------------
#-------------FONCTONS D'AFFICHAGE ET ÉDITION DES COMMANDES
#----------------------------------------------------------------------------------------------
def orders_display():                       #--- AFFICHAGE DE LA LISTE DES COMMANDES
    #----Vider le tableau
    for x in table.get_children():
        table.delete(x)
        
    lblImage['image'] = img_file_wait
    lab1['text'] ="Sélectionnez une commande et afficher \n ses détails ici. \n\t Double-cliquez sur une commande pour plus de détails."
    orders_head['bg'] = 'white'
    orders_head['fg'] = 'black'
    customers_head['bg'] = 'blueviolet'
    customers_head['fg'] = 'white'
    products_head['bg'] = 'blueviolet'
    products_head['fg'] = 'white'
    lab2['text'] =''
    lab3['text'] =''
    lab4['text'] =''
    lab5['text'] =''
    btn_deliver['text'] = ''
    btn_deliver['bg'] = 'black'
    btn_update_button['text'] =''
    btn_update_button['command'] =''
    btn_delete_button['text'] =''
    btn_delete_button['command'] =''
    lblImage.unbind("<Button-1>") # Supprimer la liaison (bind) de lblImage
    search_label['state'] = 'normal'
    search_combo['state'] = 'readonly'
    search_entry['state'] = 'normal'
    #Ajout de la barre de recherche
    search_label['text'] = 'Rechercher commande par '
    search_combo['values'] = ["Nom Client","État","Date"]
    search_combo.current(0)
    search_entry.bind('<Return>', orders_search)
    search_entry.bind('<KeyRelease>', orders_search)
    
    #Ajout des entêtes
    table.heading(1, text = 'ID')
    table.heading(2, text = 'NOM DU CLIENT')
    table.heading(3, text = 'MONTANT')
    table.heading(4, text = 'ÉTAT')
    table.heading(5, text = 'DATE')
    table.heading(6, text = '')
    #Ajout des colonnes
    table.column(1, width = 10)
    table.column(2, width = 200)
    table.column(3, width = 100)
    table.column(4, width = 70)
    table.column(5, width = 130)
    #------------------------------------------------------------------------------------------------------------
    #----------AFFICHAGE DE LA LISTE  DES COMMANDES
    #-----------------------------------------------------------------------------------------------------------
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    select = cur.execute("SELECT * FROM orders WHERE deleted = 0 ORDER BY state ASC, date_order DESC")
    var1 = int()
    var2 = ''
    var3 = ''
    var4 = ''
    var5 = ''
    cur2 =conn.cursor()
    for row in select:
        var1 = row[0]   # ID cmd
        var2 = row[1]   # ID client
        var3 = row[2]   # Cout total
        var4 = row[3]   # Etat 
        var5  = row[4]  # Date
        print()
        if var4 == 0:
            var4 = 'En cours'
        else:
            var4 = 'Réglée'
        # Récupérer nom du client s'il existe
        select2 = cur2.execute("SELECT name FROM customers WHERE id = (?)",(var2,))
        select2=select2.fetchall()
        for row in select2:
            if row[0] != '':
                var2 = row[0] # Remplacer ID client par son nom si possible
        list = [var1,var2,var3,var4,var5]
        table.insert('', END, value = list)
    cur.close()
    cur2.close()
    conn.close()
    #-----------Événement à la selection d'un enregistrement
    table.unbind("<<TreeviewSelect>>") # Supprimer les dernières liaisons (bind)
    table.bind('<<TreeviewSelect>>', orders_view)

def orders_view(event):                     #--- AFFICHAGE DES DÉTAILS D'UNE COMMANDE SÉLECTIONNÉ
    details_label['text'] = ''
    
    selected_item = table.selection()  # Récupérer l'élément sélectionné dans le Treeview
    if selected_item:
        values = table.item(selected_item)['values']
        # Accéder directement aux valeurs sans vérification explicite
        id = int(values[0])
        name = values[1]
        cost = values[2]
        state = values[3]
        date = values[4]

        if str(state) == 'Réglée':
            file = resource_path("files/img/orders/cmd1.png")
            btn_deliver['text'] = ''
            btn_deliver['state'] = 'disabled'
            btn_deliver['bg'] = 'black'
            lbl_deliver['image'] =img_ok
            lbl_deliver.place(x=1135, y=505)
        else:
            file = resource_path("files/img/orders/cmd2.png")
            lbl_deliver['image'] = ''
            lbl_deliver['bg'] = 'black'
            btn_deliver['text'] = 'Régler'
            btn_deliver['state'] = 'normal'
            btn_deliver['bg'] = 'green'
            btn_deliver['command'] = order_confirm_deliver
            btn_deliver.place(x=805, y=565)
                    
        file_exists = os.path.exists(file)
        if file_exists:
            imgOrder = file
        else:
            imgOrder = ''
        
        load = Image.open(imgOrder)
        load.thumbnail((100, 100))
        sphoto = ImageTk.PhotoImage(load)    
        profile[1] = sphoto
        lblImage['image'] = sphoto
        lblImage.place(x=700, y=490, width =100, height =110 )
        lblImage.bind("<Button-1>", lambda event, idSelect=id, nameSelect=name, costSelect=cost, stateSelect=state, dateSelect=date: orders_open_image(idSelect, nameSelect, costSelect, stateSelect, dateSelect ))
        table.bind("<Double-1>", lambda event, idSelect=id, nameSelect=name, costSelect=cost, stateSelect=state, dateSelect=date: orders_open_image(idSelect, nameSelect, costSelect, stateSelect, dateSelect ))
        table.bind("<Return>", lambda event, idSelect=id, nameSelect=name, costSelect=cost, stateSelect=state, dateSelect=date: orders_open_image(idSelect, nameSelect, costSelect, stateSelect, dateSelect ))
        lab1['text'] = "NOM DU CLIENT:  " + str(name)
        lab1.place(x=800, y=500)
        lab2['text'] = "MONTANT NET  :  " + str(cost)
        lab2.place(x=800, y=520)
        lab3['text'] = "DATE :  {0}     ||        ÉTAT : {1}".format(str(date), str(state))
        lab3.place(x=800, y=540)
        btn_update_button['text'] = 'Imprimer une facture'
        btn_update_button['command'] = orders_print
        btn_update_button.place(x=980, y=565, width=140)
        btn_delete_button['text'] ='Supprimer'
        btn_delete_button['command'] = orders_confirm_delete
        btn_delete_button.place(x=1125, y=565)

        # Visualiser les details de la commande en même temps sur une petite fenêtre
        #orders_open_image(id, name, cost, state, date) 

def orders_delivered():                      #--- COMMANDE LIVRÉE (RÉGLÉE)
    # Fermer tous les Toplevel existants
    for widget in tk.Toplevel.winfo_children(root):
        if isinstance(widget, tk.Toplevel):
            widget.destroy()

    global get_pass
    get_pass=PassGetEntry.get()
    
    #----Enlever le label info mot de passe 
    pass_lab.destroy()
    PassGetLab.destroy()
    PassGetEntry.destroy()
    PassReg.destroy()
    PassInfo.destroy()
    close_conf_btn.destroy()
    
    if get_pass == enterprise['password'] :
        id = int(table.item(table.selection())['values'][0])
        name = table.item(table.selection())['values'][1]
        cost = table.item(table.selection())['values'][2]
                
        # Connexion à la base de données
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        # Vérifier et marquer la commande comme réglée (state = 1)
        update_order_state = cursor.execute("UPDATE orders SET state = 1,  date_delivery = datetime('now') WHERE id_order = ?", (id,))
        conn.commit()
        # Mettre à jour la quantité de produits dans la base de données
        cursor.execute("""
            UPDATE products 
            SET unit = unit - (
                SELECT c.unit 
                FROM contain c 
                WHERE c.id_product = products.id_product 
                AND c.id_order = ?
            )
            WHERE id_product IN (
                SELECT id_product 
                FROM contain 
                WHERE id_order = ?
            )
        """, (id, id))
        
        conn.commit()
        # Fermer la connexion à la base de données
        cursor.close()
        conn.close()
        # Message d'alert
        txt = 'Félicitation! Vous avez réglé la commande de {0}.(MONTANT OBTENU : {1})'.format(str(name), str(cost))
        #cmd_msg['text'] = txt
        alert_msg['text'] = "Dernière action :" + txt
        alert_msg['bg'] = bg_success
        close_alert['image'] = close_ico
        print("\a")
        orders_display()  #----ACTUALISATION

    else:
        order_confirm_deliver(passinfo='Mot de passe incorrecte. Veuillez réessayer.')

def order_confirm_deliver(passinfo=' '):    #--- CONFIRMATION DE LA LIVRAISON DE COMMANDE
    # Fermer tous les Toplevel existants
    for widget in tk.Toplevel.winfo_children(root):
        if isinstance(widget, tk.Toplevel):
            widget.destroy()
    
    # Vérification du stock des produits avant de confirmer
    # Récupérer l'ID du produit à régler
    order_id = int(table.item(table.selection())['values'][0])

    # Connexion à la base de données
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Récupérer la liste des produits inexistants
    list_inexistant_products = []

    # Récupérer les produits existants
    cursor.execute("SELECT id_product FROM products")
    existing_products = [prod[0] for prod in cursor.fetchall()]

    # Récupérer les produits de la commande spécifique
    cursor.execute("""
        SELECT contain.id_product AS cont_prod_id
        FROM orders 
        JOIN contain ON orders.id_order = contain.id_order
        WHERE orders.id_order = ? 
    """, (int(order_id),))
    order_products = [prod[0] for prod in cursor.fetchall()]

    # Identifier les produits inexistants dans la commande
    list_inexistant_products = [prod for prod in order_products if prod not in existing_products]

    # Récupérer la liste des produits supprimés
    list_deleted_products = []
    # Récupérer les produits supprimés contenus par la commande sélectionné
    cursor.execute("""
        SELECT products.id_product AS prod_id, products.name_product AS prod_name
        FROM orders 
        JOIN contain ON orders.id_order = contain.id_order
        JOIN products ON contain.id_product = products.id_product
        WHERE orders.id_order = ? AND products.deleted = 1
    """, (int(order_id),))
    products = cursor.fetchall()
    # Ajouter à la liste des produits supprimés
    for product in products:
        product_name = product[1]
        list_deleted_products.append(product_name)

    # Récupérer la liste des produits insuffisants
    list_insufficient_products = []
    # Récupérer les produits contenus par la commande sélectionné
    cursor.execute("""
        SELECT products.id_product AS prod_id 
        FROM orders 
        JOIN contain ON orders.id_order = contain.id_order
        JOIN products ON contain.id_product = products.id_product
        WHERE orders.id_order = ?
    """, (int(order_id),))
    products = cursor.fetchall()
    for product in products:
        product_id = int(product[0])
        # Vérifier le stock pour chaque commande
        cursor.execute("""
            SELECT p.name_product AS product_name, p.unit AS stock, c.unit AS ordered
            FROM products p
            JOIN contain c ON p.id_product = c.id_product
            WHERE p.id_product = ? AND c.id_order = ?
        """, (product_id, int(order_id)))
        result = cursor.fetchone()
        # Ajouter à la liste des produits au stock insuffisants
        if result and result[1] < result[2]:
            list_insufficient_products.append(str(result[0]))
    # Fermeture de la connexion à la base de données
    conn.close()

    # Afficher le message approprié en fonction du disponibilité et du stock des produits
    if list_inexistant_products:
        fail_msg = f"Les produits suivants n'existent pas dans votre base de données ou ont été supprimés: {list_inexistant_products}. Veuillez  d'abord les ajouter." \
            if len(list_inexistant_products) >= 2 else f"Le produit suivant n'existe pas dans votre base de données ou a été supprimé: {list_inexistant_products}.Veuillez  d'abord l'ajouter."
        alert_msg['text'] = f"Dernière Message: Alert! {fail_msg}"
        alert_msg['bg'] = bg_fail
    elif list_deleted_products:
        fail_msg = f"Les produits suivants ont été supprimés: {list_deleted_products}. Veuillez  d'abord les rajouter." \
            if len(list_deleted_products) >= 2 else f"Le produit suivant a été supprimé: {list_deleted_products}.Veuillez  d'abord le rajouter."
        alert_msg['text'] = f"Dernière Message: Alert! {fail_msg}"
        alert_msg['bg'] = bg_fail
    elif list_insufficient_products:
        fail_msg = f"Le stock des produits {list_insufficient_products} est insuffisant. Veuillez  d'abord remplir le stock de ces produits." \
            if len(list_insufficient_products) >= 2 else f"Le stock du produit {list_insufficient_products} est insuffisant.  Veuillez  d'abord remplir le stock de ce produit."
        alert_msg['text'] = f"Dernière Message: Alert! {fail_msg}"
        alert_msg['bg'] = bg_fail
    else:
        global pass_lab
        pass_lab=tk.Label(root)
        pass_lab.place(x=0, y=45, width='1200', height='850')
        
        global close_conf_btn
        close_conf_btn=tk.Button(root, text='X', bg='red', command = order_dismiss_deliver)
        close_conf_btn.pack(side=TOP, anchor=E, pady = 5,padx=15)
        
        global PassGetLab
        PassGetLab =tk.Label(root, text='Entrer votre mot de passe', font=('times new roman', 18, 'bold'))
        PassGetLab.pack()
        
        global PassGetEntry
        PassGetEntry =tk.Entry(root,show='●')
        PassGetEntry.pack()
        
        global PassReg
        PassReg = tk.Button(root, text='Enregistrer', font=('times new roman', 10, 'bold'), command = orders_delivered)
        PassReg.pack(side = TOP, pady = 5)
        
        global PassInfo
        PassInfo =tk.Label(root, text=passinfo, font=('times new roman', 10, 'italic'))
        PassInfo.pack()
        
def order_dismiss_deliver():                #--- ANNULER LA LIVRAISON (RÉGLEMENT)
    #----Enlever le label info mot de passe 
    pass_lab.destroy()
    PassGetLab.destroy()
    PassGetEntry.destroy()
    PassReg.destroy()
    PassInfo.destroy()
    close_conf_btn.destroy()

def orders_delete():                        #--- SUPPRESSION D'UNE COMMANDE
    # Fermer tous les Toplevel existants
    for widget in tk.Toplevel.winfo_children(root):
        if isinstance(widget, tk.Toplevel):
            widget.destroy()

    id = int(table.item(table.selection())['values'][0])
    name = str(table.item(table.selection())['values'][1])
    state = str(table.item(table.selection())['values'][3])
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    try:
        cursor.execute("UPDATE orders SET deleted = 1 WHERE id_order = ?", (id,))
        conn.commit()

        lab1['text'] = f"La Commande de {name} a été supprimée avec succès..."
        alert_msg['text'] = "Dernière action : La commande n° {0} de {1} a été supprimé...".format(str(id),str(name))
        alert_msg['bg'] = bg_success
        close_alert['image'] = close_ico
        print("\a")
        lblImage['image'] =img_file_wait
        lab2['text'] =''
        lab3['text'] =''
        lab4['text'] =''
        lab5['text'] =''
        btn_update_button['text'] =''
        btn_update_button['command'] =''
        btn_delete_button['text'] =''
        btn_delete_button['command'] =''
        orders_display()
    except Exception as e:
        lab1['text'] = f'Erreu de suppression.\n Réessayez s\'il vout plâit. {e}.'
        
    cursor.close()
    conn.close()

def orders_confirm_delete():                #--- CONFIRMATION DE SUPPRESSION D'UNE COMMANDE
    btn_deliver['text'] = ''
    btn_deliver['command'] = ''
    btn_deliver['bg'] = 'black'
    lbl_deliver['image'] = ''
    id = int(table.item(table.selection())['values'][0])
    name = table.item(table.selection())['values'][1]
    state = table.item(table.selection())['values'][3]
    lab1['text'] = "Supprimer la commande de {0} ? \n <<Commande {1} >>".format(str(name),str(state))
    lab2['text'] =''
    lab3['text'] =''
    lab4['text'] =''
    lab5['text'] =''
    btn_update_button['text'] = 'Annuler'
    btn_update_button['command'] = orders_cancel_delete
    btn_update_button.place(x=980, y=565, width=140)
    btn_delete_button['text'] ='Confirmer'
    btn_delete_button['command'] = orders_delete
    btn_delete_button.place(x=1125, y=565)
    
def orders_cancel_delete():                 #--- ANNULATION DE LA SUPPRESSION D'UNE COMMANDE
    id = int(table.item(table.selection())['values'][0])
    name = table.item(table.selection())['values'][1]
    cost = table.item(table.selection())['values'][2]
    state = table.item(table.selection())['values'][3]
    date = table.item(table.selection())['values'][4]
    if str(state) == 'Réglée':
        file = resource_path("files/img/orders/cmd1.png")
        btn_deliver['text'] = ''
        btn_deliver['state'] = 'disabled'
        btn_deliver['bg'] = 'black'
        lbl_deliver['image'] =img_ok
        lbl_deliver.place(x=1135, y=505)
    else:
        file = resource_path("files/img/orders/cmd2.png")
        lbl_deliver['image'] = ''
        lbl_deliver['bg'] = 'black'
        btn_deliver['text'] = 'Régler'
        btn_deliver['state'] = 'normal'
        btn_deliver['bg'] = 'green'
        btn_deliver['command'] = orders_delivered
        btn_deliver.place(x=805, y=565)
        
        
    file_exists = os.path.exists(file)
    if file_exists:
        imgOrder = file
    else:
        imgOrder = ''
    
    load = Image.open(imgOrder)
    load.thumbnail((100, 100))
    sphoto = ImageTk.PhotoImage(load)    
    profile[1] = sphoto
    lblImage['image'] = sphoto
    lblImage.place(x=700, y=490, width =100, height =110 )
    lab1['text'] = "NOM DU CLIENT:  " + str(name)
    lab1.place(x=800, y=500)
    lab2['text'] = "MONTANT NET  :  " + str(cost)
    lab2.place(x=800, y=520)
    lab3['text'] = "DATE :  {0}     ||        ÉTAT : {1}".format(str(date), str(state))
    lab3.place(x=800, y=540)
    btn_update_button['text'] = 'Imprimer une facture'
    btn_update_button['command'] = orders_print
    btn_update_button.place(x=980, y=565, width=140)
    btn_delete_button['text'] ='Supprimer'
    btn_delete_button['command'] = orders_confirm_delete
    btn_delete_button.place(x=1125, y=565)

def orders_search(event):                   #--- RECHERCHER UNE COMMANDE
    if search_combo.get() == 'Nom Client':
        for x in table.get_children():
            table.delete(x)
        name = search_entry.get()
        conn = sqlite3.connect(db_path)
        cur = conn.cursor()
        name_like = name+'%'
        #------------------------------------------------------------------------------------------------------------
        #----------AFFICHAGE DE LA LISTE  DES COMMANDES
        #-----------------------------------------------------------------------------------------------------------
        conn = sqlite3.connect(db_path)
        cur = conn.cursor()
        select = cur.execute("SELECT orders.id_order, customers.name,  orders.total_cost, orders.state, orders.date_order \
                            FROM customers JOIN orders JOIN contain \
                            ON (customers.id = orders.id_customer AND orders.id_order = contain.id_order) \
                            WHERE customers.name LIKE (?)",(name_like,))
        select = select.fetchall()
    if search_combo.get() == 'État':
        for x in table.get_children():
            table.delete(x)
        name = search_entry.get()
        if (name == 'r') | (name == 'R'):
            state_like = 1
        else:
            state_like = 0
        conn = sqlite3.connect(db_path)
        cur = conn.cursor()
        conn = sqlite3.connect(db_path)
        cur = conn.cursor()
        select = cur.execute("SELECT orders.id_order, customers.name,  orders.total_cost, orders.state, orders.date_order \
                            FROM customers JOIN orders JOIN contain \
                            ON (customers.id = orders.id_customer AND orders.id_order = contain.id_order) \
                            WHERE orders.state = (?)",(state_like,))
        select = select.fetchall()
    if search_combo.get() == 'Date':
        for x in table.get_children():
            table.delete(x)
        name = search_entry.get()
        conn = sqlite3.connect(db_path)
        cur = conn.cursor()
        date_like = name+'%'
        #------------------------------------------------------------------------------------------------------------
        #----------AFFICHAGE DE LA LISTE  DES COMMANDES
        #-----------------------------------------------------------------------------------------------------------
        conn = sqlite3.connect(db_path)
        cur = conn.cursor()
        select = cur.execute("SELECT orders.id_order, customers.name,  orders.total_cost, orders.state, orders.date_order \
                            FROM customers JOIN orders JOIN contain \
                            ON (customers.id = orders.id_customer AND orders.id_order = contain.id_order) \
                            WHERE orders.date_order LIKE (?)",(date_like,))
        select = select.fetchall()
    var1 = int()
    var2 = ''
    var3 = ''
    var4 = ''
    var5 = ''
    for row in select:
        var1 = row[0]
        var2 = row[1]
        var3 = row[2]
        var4 = row[3]
        var5  = row[4]
        print()
        if var4 == 0:
            var4 = 'En cours'
        else:
            var4 = 'Réglée'
        list = [var1,var2,var3,var4,var5]
        table.insert('', END, value = list)
    cur.close()
    conn.close()
    #-----------Événement à la selection d'un enregistrement
    table.bind('<<TreeviewSelect>>', orders_view)

#---------------------------------------------------------------------------------
#        IMPRESSSION DE LA FACTURE
#---------------------------------------------------------------------------------    
def orders_print():     #------ Imprimer la facture
    #---------------------------------------------------------------------------------
    #        IMPRESSSION EN PAPIER EXCEL EXCEL
    #--------------------------------------------------------------------------------- 
    ido = 0
    global id_last
    if id_last != 0:
        ido = id_last
    else:
        ido = table.item(table.selection())['values'][0]
    print(ido)
    conn = sqlite3.connect(db_path)
    print_cur = conn.cursor()
    select_a = print_cur.execute("SELECT C.name,C.phone,C.email,O.id_order,O.total_cost,O.date_order,D.unit,P.name_range,P.name_product,D.cost,O.state \
                                FROM customers as C, \
                                Orders as O, \
                                contain as D, \
                                products as P \
                                WHERE O.id_order = (?)\
                                AND C.id = O.id_customer \
                                AND O.id_order = D.id_order\
                                AND D.id_product = P.id_product \
                                ",(ido,))
    select_all = select_a.fetchall()
    print(select_all)
    customer_infos = {'name':'','phone':'','email':''}
    order_infos = {'id':'', 'total':'','date':'','state': ''}
    unit_infos = []
    range_infos = []
    product_infos = []
    cost_infos= [] 
    for row in select_all:
        print(row)
        customer_infos['name'] = row[0]
        customer_infos['phone'] = row[1]
        customer_infos['email'] = row[2]
        order_infos['id'] = row[3]
        order_infos['total'] = row[4]
        order_infos['date'] = row[5]
        unit_infos.append(row[6])
        range_infos.append(row[7])
        product_infos.append(row[8])
        cost_infos.append(row[9])
        order_infos['state'] = row[10]
        print('Infos client :',customer_infos.values())
        print('Infos commande :',order_infos.values())
        print('Quantités :',unit_infos)
        print('Catégories :',range_infos)
        print('Produits :',product_infos)
        print('Coût :',cost_infos)
    print_cur.close()
    conn.close()

    # Formattage de Date
    date_str = order_infos["date"]  # Remplacez ceci par votre propre chaîne de date
    # Convertir la chaîne de date en objet datetime
    date_obj = datetime.strptime(date_str, '%Y-%m-%d %H:%M:%S.%f' if len(date_str) > 19 else '%Y-%m-%d %H:%M:%S' if len (date_str) > 10 else '%Y-%m-%d' )
    # Formater la date selon le format requis 'dd-mm-YYYY,HH:MM:SS'
    formatted_date = date_obj.strftime('%d-%m-%Y,%H:%M:%S.%f')
    # Assigner la date formatée à order_infos["date"]
    order_infos["date"] = formatted_date

    #----------------------------------------------------------------
    #-------------------CRÉATION DE LA FACTURE-----------------------
    # Charger le fichier Excel existant
    wb = openpyxl.load_workbook(old_excel_file_path)

    # Sélectionner la feuille active
    sheet = wb.active
    # Ajouter les informations d'entreprise
    sheet['A2'] = enterprise['name']
    sheet['A5'] = 'Adresse   : ' +enterprise['from']
    sheet['A6'] = 'Téléphone : {0}'.format(enterprise['phone'])
    sheet['A7'] = 'Email : ' + enterprise['email']

    # Ajouter le numéro et la date de commande 
    sheet['B8'] = 'FACTURE N°{0}'.format(order_infos['id'])
    sheet['B9'] = 'DATE: {0}'.format(order_infos['date'])
    # Ajouter les informations du client
    sheet['A11'] = 'Nom Complet : ' + customer_infos['name']
    if (customer_infos['phone'] != '') & (customer_infos['phone'] != 0) & (customer_infos['phone'] != None):
        sheet['A12'] = 'Téléphone : {0}'.format(customer_infos['phone'])
    else:
        sheet['A12'] = ''
    if customer_infos['email'] != '':
        sheet['A13'] = 'Email : {0}'.format(customer_infos['email'])
    else:
        sheet['A13'] = ''

    # Ajouter les informations sur les unités
    linex = 15
    x=0
    for i in unit_infos:
        sheet.cell(row=linex, column=1).value = f'{unit_infos[x]} \t {range_infos[x]}  \t {product_infos[x]}'
        sheet.cell(row=linex, column=2).value = str(cost_infos[x]) + ' ' + enterprise['devise']
        linex += 1
        x+=1
    while (linex <= 26):
        sheet.cell(row=linex, column=1).value = ''
        sheet.cell(row=linex, column=2).value = ''
        linex += 1


    # Ajouter le total
    sheet['B27'] = str(f"{order_infos['total']:.2f}") + ' ' + enterprise['devise']
    sheet['B28'] = str(f"{enterprise['tva']:.2f}") + ' ' + enterprise['devise']
    sheet['B29'] = str(f"{enterprise['frais-sup']:.2f}") + ' ' + enterprise['devise']
    sheet['B30'] = str(f"{order_infos['total'] + enterprise['tva'] + enterprise['frais-sup']:.2f}") + ' ' + enterprise['devise']
    # Récupérer la date et l'heure actuelles
    now = datetime.now()
    # Formater la date et l'heure
    now = now.strftime("%d-%m-%Y,%H:%M:%S")
    sheet['A31'] = 'Facture imprémée le {0}'.format(now)
    #Infos de l'entreprise
    sheet['A34'] = 'Entreprise : ' + enterprise['name']+', ' +'Téléphone : ' + str(enterprise['phone'])+', ' +'Email : ' + enterprise['email'] + ', '
    sheet['A35'] = 'Adresse   : ' +enterprise['from']
    # Enregistrer les modifications
    wb.save(old_excel_file_path)
    #---------------------------------------------------------------------------------
    #        IMPRESSSION EN PAPIER EXCEL TEXTE
    #--------------------------------------------------------------------------------- 
    conn = sqlite3.connect(db_path)
    print_cur = conn.cursor()
    select_a = print_cur.execute("SELECT C.name,C.phone,C.email,O.total_cost,O.date_order,O.state,D.unit,P.name_range,P.name_product,D.cost \
                                FROM customers as C, \
                                Orders as O, \
                                contain as D, \
                                products as P \
                                WHERE O.id_order = (?)\
                                AND C.id = O.id_customer \
                                AND O.id_order = D.id_order\
                                AND D.id_product = P.id_product \
                                ",(ido,))
    select_all = select_a.fetchall()
    print(select_all)
    customer_infos = {'name':'','phone':'','email':''}
    order_infos = {'total':'','date':'','state': ''}
    unit_infos = []
    range_infos = []
    product_infos = []
    cost_infos= [] 
    for row in select_all:
        print(row)
        customer_infos['name'] = row[0]
        customer_infos['phone'] = row[1]
        customer_infos['email'] = row[2]
        order_infos['total'] = row[3]
        order_infos['date'] = row[4]
        order_infos['state'] = row[5]
        unit_infos.append(row[6])
        range_infos.append(row[7])
        product_infos.append(row[8])
        cost_infos.append(row[9])
        print('Infos client :',customer_infos.values())
        print('Infos commande :',order_infos.values())
        print('Quantités :',unit_infos)
        print('Catégories :',range_infos)
        print('Produits :',product_infos)
        print('Coût :',cost_infos)
    print_cur.close()
    conn.close()

    # Formattage de Date
    date_str = order_infos["date"] 
    # Convertir la chaîne de date en objet datetime
    date_obj = datetime.strptime(date_str, '%Y-%m-%d %H:%M:%S.%f' if len(date_str) > 19 else '%Y-%m-%d %H:%M:%S' if len (date_str) > 10 else '%Y-%m-%d'  )
    # Formater la date selon le format requis 'dd-mm-YYYY,HH:MM:SS'
    formatted_date = date_obj.strftime('%d-%m-%Y,%H:%M:%S.%f')
    # Assigner la date formatée à order_infos["date"]
    order_infos["date"] = formatted_date
    
    # Récupérer la date et l'heure actuelles
    now = datetime.now()
    # Formater la date et l'heure
    now = now.strftime("%d-%m-%Y,%H:%M:%S")

    #----------------------------------------------------------------
    #-------------------CRÉATION DE LA FACTURE-----------------------
    bd='||'
    hd='='
    hd2='-'
    sp=' '
    wd=80
    wd2=38
    if enterprise['name'].count('')%2 == 0 :
        enterprise_name = enterprise['name']+' '
    else:
        enterprise_name = enterprise['name']
    side_wd = wd2-int((enterprise_name.count('')/2))
    br = '\n'
    righter = wd2 + int((wd2*1/3))
    body = 10
    x = 0
    f = open(old_text_file_path, "w")
    with f as filout:
        filout.write('{0}\n'.format(hd*wd))
        filout.write('{0} Appelez-nous au {1} \n'.format(sp*righter,enterprise['phone']))
        filout.write('{0}\n'.format(hd2*wd))
        filout.write('{0}{1}{2}{3}{4}\n'.format(bd, sp*side_wd, enterprise_name, sp*side_wd, bd ) )
        filout.write('{0}\n'.format(hd2*wd))
        filout.write('{0}\n'.format(hd*wd))
        filout.write('{0}{1}VOTRE FACTURE   {2}{3}\n'.format(bd,sp*30,sp*30,bd ))
        filout.write('{0}\n'.format(hd2*wd))
        filout.write('Nom Client : {0} \n'.format(customer_infos['name']))
        if (customer_infos['phone'] != '') & (customer_infos['phone'] != 0) & (customer_infos['phone'] != None):
            filout.write('Téléphone  : {0} \n'.format( customer_infos['phone']))
        if customer_infos['email'] != '':
            filout.write('Email      : {0} \n'.format(customer_infos['email']))

        filout.write('{0}\n'.format(hd2*wd))
        filout.write('Le(s) produit(s) que vous avez commandé(s)\n')
        filout.write('{0}\n'.format(hd2*wd))
        for row in unit_infos:
            filout.write('{0}        '.format(unit_infos[x]))
            filout.write('{0}        '.format(range_infos[x]))
            filout.write('{0}        '.format(product_infos[x]))
            filout.write('{0} \n'.format(cost_infos[x]))
            x+=1
        filout.write(br)
        filout.write('{0}Montant Net à payer :{1} \n'.format(sp*righter,order_infos['total']))
        if x <= body:
            filout.write('{0}'.format(br*(body - x)))
        filout.write('{0}\n'.format(hd2*wd))
        filout.write('  CONTACTEZ {0} PAR:\n'.format(enterprise['name']))
        filout.write('  Téléphone   : {0}\n'.format(enterprise['phone']))
        filout.write('  Email       : {0}\n'.format(enterprise['email']))
        filout.write('  Adresse     : {0}\n'.format(enterprise['from']))
        filout.write('{0}\n'.format(hd2*wd))
        filout.write('Date de la commande :{0} \n'.format(order_infos['date']))
        filout.write('Facture imprimée le :{0} \n'.format(now))
        filout.write(br)
        filout.write('{0}Merci pour votre fidélité...\n'.format(sp*righter))
        filout.write('{0}\n'.format(hd*wd))
    #----------------------------------------------------------------
    #-------------------IMPRESSION DE LA FACTURE-----------------------
    file_to_print = filedialog.askopenfilename( 
      initialdir=f"{invoices_dir}", title="Select file",  
      filetypes=(("Excel/Text files", "*.xlsx; *.txt"), ("all files", "*.*")))
    if file_to_print:
        try:
            if sys.platform.startswith('win'):
                # Impression sous Windows
                win32api.ShellExecute(0, "print", file_to_print, None, ".", 0)
            elif sys.platform.startswith('linux'):
                # Impression sous Linux de manière non-bloquante
                subprocess.Popen(['lp', file_to_print])  # ou ['lpr', file_to_print]

            # Message de confirmation
            txt = 'Impression en cours! La commande n°{0} de {1} a été archivée (Voir liste des commandes).'.format(ido, customer_infos['name'])
            cmd_msg['text'] = txt
            alert_msg['text'] = "Dernière action :" + txt
            alert_msg['bg'] = bg_success
            close_alert['image'] = close_ico
            
        except Exception as e:
            print(f'Erreur d\'impression : {e}')

def orders_open_image(idSelect, nameSelect, costSelect, stateSelect, dateSelect):
    # Fermer tous les Toplevel existants
    for widget in tk.Toplevel.winfo_children(root):
        if isinstance(widget, tk.Toplevel):
            widget.destroy()

    # Création d'un Toplevel pour afficher les détails de la commande
    top_level = tk.Toplevel()
    top_level.title("Détails de la commande")

    # Définir la taille fixe du Toplevel
    #top_level.geometry("700x200")
    #top_level.resizable(False,False )
    # Positionner le Toplevel sur la haut/gauche de l'écran
    window_width = top_level.winfo_reqwidth()
    window_height = top_level.winfo_reqheight()
    screen_width = top_level.winfo_screenwidth()
    screen_height = top_level.winfo_screenheight()
    x_coordinate = 0  # Position sur la gauche de l'écran
    y_coordinate = 0  # Position en haut de l'écran
    # Positionner le Toplevel
    top_level.geometry(f"+{x_coordinate}+{y_coordinate}")
    # Mettre à jour les modifications d'affichage
    top_level.update_idletasks()

    # Création des Frames pour organiser les éléments
    top_left_frame = tk.Frame(top_level)
    top_left_frame.pack(side=tk.LEFT, padx=10, pady=10, anchor='nw')

    top_right_frame = tk.Frame(top_level)
    top_right_frame.pack(side=tk.RIGHT, padx=10, pady=10, anchor='ne')

    bottom_frame = tk.Frame(top_level)
    bottom_frame.pack(side=tk.BOTTOM, padx=10, pady=10, fill=tk.BOTH, expand=True)

    # Affichage des informations de la commande dans le top_left_frame
    tk.Label(top_left_frame, text=f"ID: {idSelect}").pack(anchor='w')
    tk.Label(top_left_frame, text=f"Nom: {nameSelect}").pack(anchor='w')
    tk.Label(top_left_frame, text=f"Coût: {costSelect}").pack(anchor='w')
    tk.Label(top_left_frame, text=f"État: {stateSelect}").pack(anchor='w')
    tk.Label(top_left_frame, text=f"Date: {dateSelect}").pack(anchor='w')
    imprimer_button = tk.Button(top_left_frame, text="Imprimer facture", command=orders_print, bg="yellow")
    imprimer_button.pack()

    # Création d'un Label pour afficher l'image dans le top_right_frame
    if str(stateSelect) == 'Réglée':
        file = resource_path("files/img/orders/cmd1.png")  # Image de CMD Réglée
    else:
        file = resource_path("files/img/orders/cmd2.png")  # Image de CMD En Cours

    file_exists = os.path.exists(file)
    if file_exists:
        imgOrder = file
    else:
        imgOrder = ''

    if imgOrder:
        load = Image.open(imgOrder)
        load.thumbnail((100, 100))
        sphoto = ImageTk.PhotoImage(load)
        lblImage = tk.Label(top_right_frame, image=sphoto)
        lblImage.image = sphoto  # Garder une référence à l'image pour éviter qu'elle ne soit effacée par le garbage collector
        lblImage.pack(side=tk.TOP, padx=10, pady=10)
        if stateSelect != "Réglée":
            regler_button = tk.Button(top_right_frame, text="Régler", command=order_confirm_deliver, bg="green")
            regler_button.pack(side=tk.TOP, padx=10, pady=10)

    tk.Label(bottom_frame, text="Produits commandés", font=("Arial", 12, "bold")).pack()
    # Création du Treeview pour afficher le contenu de la commande dans bottom_frame
    tree = ttk.Treeview(bottom_frame, height=10)  # Réduire la hauteur à 10 lignes
    tree['columns'] = ('Catégorie', 'Produit', 'Prix')
    tree.heading('#0', text='Quantité')
    tree.heading('#1', text='Catégorie', anchor='w')
    tree.heading('#2', text='Produit', anchor='w')
    tree.heading('#3', text='Prix', anchor='w')
    tree.column('#0', width=80, anchor='w')  # Largeur de la colonne Nombre
    tree.column('#1', width=120, anchor='w')  # Largeur de la colonne `Catégorie`
    tree.column('#2', width=120, anchor='w')  # Largeur de la colonne `Produit`
    tree.column('#3', width=100, anchor='w')  # Largeur de la colonne `Prix`

    # Ajout des données du contenu de la commande dans le Treeview
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    query = """
        SELECT contain.unit, ranges.name_range, products.name_product, contain.cost
        FROM contain
        JOIN products ON contain.id_product = products.id_product
        JOIN ranges ON products.name_range = ranges.name_range
        WHERE contain.id_order = ?
    """

    cur.execute(query, (idSelect,))
    contain_data = cur.fetchall()
    
    for unit, his_range, product, cost in contain_data:
        tree.insert('', 'end', text=f"{unit}", values=(f"{his_range}", f"{product}", f"{cost}"))

    # Affichage du total de la commande en bas du Treeview
    tree.insert('', 'end', text='', values=(' ',))  # Ajout de deux lignes vides
    tree.insert('', 'end', text='', values=('', 'Total:', f"{costSelect}"))  # Affichage du total avec un saut de ligne

    # Ajustement de la taille du Treeview
    tree.config(height=10)  # Fixer la hauteur à 10 lignes
    tree.pack(fill=tk.BOTH, expand=True)
    if stateSelect != "Réglée":
        tk.Button(bottom_frame, text="Modifier cette commande", font=("Arial", 12, "bold"), command=lambda idSelect=idSelect, nameSelect=nameSelect, contain_data=contain_data: orders_modify(idSelect, nameSelect, contain_data, costSelect, stateSelect, dateSelect)).pack()

    conn.close()

def orders_modify(idOrder, nameCustomer, tabOrder, costOrder, stateOrder, dateOrder):
    # Choisir une catégorie
    def order_select_range(event):
        conn = sqlite3.connect(db_path)
        cur1 = conn.cursor()
        select1 = cur1.execute("SELECT name_range FROM ranges WHERE deleted = 0 ORDER BY name_range ASC")
        list1 = []
        for row in select1:
            list1.append(row)
        cur1.close()
        conn.close()
        ord_range_combo['values'] = list1
        ord_range_combo['state'] = 'readonly'

    # Choisir un produit
    def order_select_product(event):  #--- SÉLECTIONNER UN PRODUIT À COMMANDE
        nr = ord_range_combo.get()
        ord_range_combo['state'] = 'disabled'
        ord_unit_combo['state'] = 'disabled'
        ord_submit['state'] = 'disabled'
        conn = sqlite3.connect(db_path)
        cur2 = conn.cursor()
        list2 = []
        select2 = cur2.execute("SELECT name_product FROM products WHERE name_range = ? AND deleted = 0 ORDER BY name_product ASC",(nr,))
        select2 = select2.fetchall() 
        for row in select2:
            list2.append(row[0])
        cur2.close()
        conn.close()
        ord_product_label['text'] = 'Choisir un produit'
        ord_product_combo['values'] = list2
        ord_product_combo['state'] = 'readonly'
    
    # Choisir quantité
    def order_select_unit(event):
        pr = ord_product_combo.get()
        ord_range_combo['state'] = 'disabled'
        ord_product_combo['state'] = 'disabled'
        ord_submit['state'] = 'disabled'
        conn = sqlite3.connect(db_path)
        cur1 = conn.cursor()
        select_unit = cur1.execute('SELECT unit FROM products WHERE name_product = ?',(pr,))
        units=select_unit.fetchone()
        cur1.close()
        list1 = []
        for i in units:
            unit = int(i)
        for i in range(1, unit+1):
            list1.append(i)
        ord_unit_combo['values'] = list1
        ord_unit_combo['state'] = 'readonly'

    # Activer le bouton de soumission
    def order_button_submit(event):
        ord_range_combo['state'] = 'disabled'
        ord_product_combo['state'] = 'disabled'
        ord_unit_combo['state'] = 'disabled'
        ord_submit['state'] = 'normal'

    # Ajouter les produit préparé à la liste de commande
    def order_add_selection():
        add_rg = ord_range_combo.get()
        add_pr = ord_product_combo.get()
        add_un = int(ord_unit_combo.get())

        # Vérifier si la catégorie et le produit sélectionnés sont déjà dans ord_tab
        items = ord_tab.get_children()
        exist = False
        for item in items:
            category = ord_tab.item(item, 'values')[1]
            product = ord_tab.item(item, 'values')[2]
            if category == add_rg and product == add_pr:
                MessageBox.showinfo("Information", "Ce produit est déjà ajouté à la commande.")
                exist = True
                return
        if not exist:
            # Calcul du prix
            conn = sqlite3.connect(db_path)
            cur1 = conn.cursor()
            select_unit = cur1.execute('SELECT cost FROM products WHERE name_product = ?',(add_pr,))
            cost=select_unit.fetchone()
            cs = int(cost[0])
            cur1.close()
            add_cs = add_un * cs # Montant
            # Ajout dans le tableau
            ord_tab.insert('', 'end', values=(f"{add_un}", f"{add_rg}", f"{add_pr}", f"{add_cs}" ))


    # Réinitialiser la sélection des champs
    def order_reset_selection():
        ord_range_combo['state'] = 'readonly'
        ord_product_combo['state'] = 'disabled'
        ord_unit_combo['state'] = 'disabled'
        ord_submit['state'] = 'disabled'

    # Supprimer un produit de la commande
    def order_delete_product():
        # Récupérer l'élément sélectionné dans le Treeview
        selected_item = ord_tab.focus()

        if selected_item:  # Vérifier si un élément est sélectionné
            # Supprimer l'élément sélectionné du Treeview
            ord_tab.delete(selected_item)
        else:
            # Si aucun élément n'est sélectionné, afficher un message ou effectuer une action appropriée
            MessageBox.showerror("Erreur: ", "Sélectionnez d'abord un élément du tableau avant de supprimer")

    # Confirmer et modifier la commande
    def order_submit():
        try:
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()

            # Commencer une transaction
            conn.execute('BEGIN')

            # Supprimer le contenu de la commande (contain: id_order, id_product)
            delete_query = "DELETE FROM contain WHERE id_order = ?"
            cursor.execute(delete_query, (idOrder,))

            # Ajouter les éléments du tableau au contenu (contain: id_order==idOrder, id_product)
            total_cost = 0
            all_items = ord_tab.get_children()
            for item in all_items:
                new_quantity = int(ord_tab.item(item, 'values')[0])
                new_category = str(ord_tab.item(item, 'values')[1])
                new_product = str(ord_tab.item(item, 'values')[2])
                new_cost = int(ord_tab.item(item, 'values')[3])
                
                # Trouver l'id_product correspondant au nom du produit et à la catégorie
                cursor.execute("SELECT id_product FROM products WHERE name_product = ? AND name_range = ?", (new_product, new_category))
                new_id_product = cursor.fetchone()[0]

                # Ajouter les éléments à la table contain
                insert_query = "INSERT INTO contain (id_order, id_product, unit, cost) VALUES (?, ?, ?, ?)"
                cursor.execute(insert_query, (idOrder, new_id_product, new_quantity, new_cost))
                # Incrémentation du coût total
                total_cost += new_cost

            cursor.execute("UPDATE orders SET total_cost = ? WHERE id_order = ? ", (total_cost, idOrder))
            # Valider la transaction si tout s'est bien passé
            conn.commit()
            MessageBox.showinfo("Succès", "Commande mise à jour avec succès")
            orders_open_image(idOrder, nameCustomer, total_cost, stateOrder, dateOrder)

        except Exception as e:
            # En cas d'échec, annuler la transaction
            conn.rollback()
            MessageBox.showerror("Erreur", f"Erreur lors du mise à jour de la commande : {e}")

        finally:
            conn.close()

    # Créer un Toplevel pour afficher les widgets
    top = tk.Toplevel()
    top.title(f"Modification de la commande de {nameCustomer}")

    # Créer trois frames à l'intérieur du Toplevel
    top_frame = tk.Frame(top)
    top_frame.pack(side=tk.TOP, padx=10, pady=10)

    left_frame = tk.Frame(top)
    left_frame.pack(side=tk.LEFT, padx=10, pady=10)

    right_frame = tk.Frame(top)
    right_frame.pack(side=tk.RIGHT, padx=10, pady=10)

    #--- Entête: Nom Complet du client
    ord_customer_label2 = tk.Label(top_frame, text=f'Commande de {nameCustomer}', font=('times new roman',16), anchor='w')
    ord_customer_label2.grid(row=0, column=1,columnspan=8, padx=5, pady=5)

    #--- LABEL: Ajouter produit à la commandes
    prod_cap = tk.Label(left_frame, text='Ajouter un produit à la commande', font=('times new roman', 14, "bold" ))
    prod_cap.grid(row=0, column=0, columnspan=2, padx=5, pady=5)

    #--- COMBO: Sélection de Catégorie de produit
    ord_range_label = tk.Label(left_frame, text='Catégorie de produit', font=('times new roman',12), anchor='w')
    ord_range_label.grid(row=1, column=0, padx=5, pady=5)
    ord_range_combo = ttk.Combobox(left_frame, value='', font=('times new roman',12))
    ord_range_combo.bind('<Enter>', order_select_range)
    ord_range_combo.bind('<<ComboboxSelected>>', order_select_product)
    ord_range_combo.grid(row=1, column=1, padx=5, pady=5)

    #--- COMBO: Sélection de produit
    ord_product_label = tk.Label(left_frame, text='Sélectioner le produit', font=('times new roman',12), anchor='w')
    ord_product_label.grid(row=2, column=0, padx=5, pady=5)
    ord_product_combo = ttk.Combobox(left_frame, value='', font=('times new roman',12))
    ord_product_combo.bind('<<ComboboxSelected>>', order_select_unit)
    ord_product_combo.grid(row=2, column=1, padx=5, pady=5)
    ord_product_combo['state'] = 'disabled'

    #--- COMBO: Sélection d'unité (nombre) produit commandé 
    ord_unit_label = tk.Label(left_frame, text='Quantité commandée', font=('times new roman',12), anchor='w')
    ord_unit_label.grid(row=3, column=0, padx=5, pady=5)
    ord_unit_combo = ttk.Combobox(left_frame, font=('times new roman',12))
    ord_unit_combo.grid(row=3, column=1, padx=5, pady=5)
    ord_unit_combo.bind('<<ComboboxSelected>>', order_button_submit)
    ord_unit_combo['state'] = 'disabled'

    #--- BOUTON: Actualiser
    ord_reset = tk.Button(left_frame, text='Actualiser', font=('times new roman',12), bg='white', border=2, command=order_reset_selection)
    ord_reset.grid(row=4, column=0, padx=5, pady=5)

    #--- BOUTON: Ajout du produit à la commande
    ord_submit = tk.Button(left_frame, text='Ajouter produit', font=('times new roman',12), bg='blueviolet', fg='white', border=2, command=order_add_selection)
    ord_submit.grid(row=4, column=1, padx=5, pady=5)
    ord_submit['state'] = 'disabled'    


    #--- LABEL: Liste des commandes ajoutées
    ord_cap = tk.Label(right_frame, text='Liste des produits ajoutées', font=('times new roman', 14, "bold" ))
    ord_cap.grid(row=0, column=0, columnspan=2, padx=5, pady=5)

    #--- TABLEAU: Liste des commandes ajoutées
    ord_tab = ttk.Treeview(right_frame, columns=(1, 2, 3, 4), height=7, show="headings")
    ord_tab.grid(row=1, column=0, columnspan=2, padx=5, pady=5)
    ord_tab.heading(1, text="QUANTITÉ")
    ord_tab.heading(2, text="CATÉGORIE")
    ord_tab.heading(3, text="PRODUIT")
    ord_tab.heading(4, text="MONTANT")
    ord_tab.column(1, width=65)
    ord_tab.column(2, width=150)
    ord_tab.column(3, width=150)
    ord_tab.column(4, width=65)
     
    for un, rg, pr, cost in tabOrder:
        ord_tab.insert('', 'end', values=(f"{un}", f"{rg}", f"{pr}", f"{cost}"))


    #--- BOUTON: Ajout de la commande
    ord_register = tk.Button(right_frame, text='Enregistrer la commande', font=('times new roman',12), bg='blueviolet', fg='white', border=2, command=order_submit)
    ord_register.grid(row=2, column=0, padx=5, pady=5)

    #--- BOUTON: Suppression de la commande
    ord_delete = tk.Button(right_frame, text='Supprimer de la commande', bg='red', fg='white', font=('times new roman',12), command=order_delete_product)
    ord_delete.grid(row=2, column=1, padx=5, pady=5)


#=======================================================================================
#-------------FONCTIONS D'AJOUT DES COMMANDES
#=======================================================================================
def cmd_close_print_screen():   #--- FERMETURE DU WIDGET AFFICHÉ APRÈS COMMANDE
    finish_tab.destroy()
    print_btn.destroy()
    waiting_btn.destroy()
    cmd_close_btn.destroy()
    cmd_tab_erase()

def cmd_waiting_print():        #--- MISE EN ATTENTE D'UNE COMMANDE 
    txt = 'Commande n°{0} de {1} mise en attente. Vous pouvez imprimer la facture plus tard (Voir liste des commandes).'.format(id, cs)
    cmd_msg['text'] = txt
    alert_msg['text'] = "Dernière action :" + txt
    alert_msg['bg'] = bg_secondary
    close_alert['image'] = close_ico
    finish_tab.destroy()
    print_btn.destroy()
    waiting_btn.destroy()
    cmd_close_btn.destroy()
    cmd_tab_erase()

def cmd_registered():           #--- COMMANDE ENREGISTRÉE
    alert_msg['text'] = ""
    conn = sqlite3.connect(db_path)
    mydatetime=datetime.now()
    if cs_exists:
        cur0 = conn.cursor() 
        insert = cur3.execute("UPDATE customers SET last_order = datetime('now'), deleted = 0 WHERE id= (?)",(id,))
        conn.commit()
        cur0.close()
    else:
        ck_phone = 0
        ck_email = 0
        ck_up = ''
        if tel is not None:
            cur1 = conn.cursor()
            select2 = cur1.execute("SELECT id, email FROM customers WHERE name = (?) AND phone = (?) ",(cs,tel,))
            select2 = select2.fetchall()
            for row in select2:
                ck_phone = row[0]
                ck_up = row[1]
            cur1.close()
        if email != '':
            cur2 = conn.cursor()
            select3 = cur2.execute("SELECT id, phone FROM customers WHERE name = (?) AND email = (?) ",(cs,email,))
            select3 = select3.fetchall()            
            for row in select3:
                ck_email = row[0]
                ck_up = int()
                ck_up = row[1]
            cur2.close()
        if ck_phone != 0:
            id = ck_phone
            cur3 = conn.cursor()
            if (ck_up == '') & (email != ''):
                update2 = cur3.execute('UPDATE customers SET email = (?), last_order = datetime("now") , deleted = 0 WHERE id = (?)',(email, id,))
                conn.commit()
            else:
                update2 = cur3.execute('UPDATE customers SET last_order = datetime("now") , deleted = 0 WHERE id = (?)',(id,))
                conn.commit()
            cur3.close()
        elif ck_email != 0:
            id = ck_email
            cur4 = conn.cursor()
            if (ck_up is None) & (tel is not None):
                update3 = cur4.execute('UPDATE customers SET phone = (?), last_order = datetime("now") , deleted = 0 WHERE id = (?)',(tel, id,))
                conn.commit()
            else:
                update3 = cur4.execute('UPDATE customers SET last_order = datetime("now") , deleted = 0 WHERE id = (?)',(id,))
                conn.commit()
            cur4.close()
        else:
            id = 0
            cur5 =  conn.cursor()
            insert1 = cur5.execute('INSERT INTO customers (name,phone,email,date_in,last_order) VALUES (?, ?, ?, datetime("now"), datetime("now")  )',(cs,tel,email,))
            conn.commit()
            id = cur5.lastrowid
            cur5.close()
    #------ENREGISTREMENT DE LA COMMANDE
    #print(id)
    cur6 =  conn.cursor()
    state = 0
    insert2 = cur6.execute('INSERT INTO orders (id_customer, total_cost, date_order, state) VALUES (?, ?, datetime("now"), ?)',(id,total_cos,state,))
    conn.commit()
    global id_last
    id_last = cur6.lastrowid
    #print(id_last)
    cur6.close()
    #------ENREGISTREMENT DU CONTENU DE LA COMMANDE
    cur7 =  conn.cursor()
    c= 0
    print(nb_pr )
    while c < nb_pr:
        insert3 = cur7.execute('INSERT INTO contain (id_order, id_product, unit, cost) VALUES (?,?,?,?) ',(id_last,cmd_pr_ids[c],cmd_un_list[c],cmd_ct_list[c],))
        conn.commit()
        c+=1
    cur7.close()
    conn.close()
    global finish_tab
    finish_tab = tk.Label(tab1,text= 'Commande enregistré...\n Montant total: {0}'.format(total_cos),font = ('times New Roman', 35, 'bold'), bg='white')
    finish_tab.place(x=0, y=0, width=700, height =400)
    global print_btn
    print_btn =tk.Button(tab1, text = 'Imprimer la facture', bg = 'greenyellow',font = ('times New Roman', 25, 'bold'), command=orders_print)
    print_btn.place(x=25, y = 300)
    global waiting_btn
    waiting_btn =tk.Button(tab1, text = 'Mettre en attente', bg = 'yellow', font = ('times New Roman', 25, 'bold'), command=cmd_waiting_print)
    waiting_btn.place(x=400, y = 300)
    global cmd_close_btn
    cmd_close_btn = tk.Button(tab1,image = close_cmd, command = cmd_close_print_screen)
    cmd_close_btn.place(x=630, y=0, width = 60, height=20)
    orders_display()    # Actualisation de l'affichage des commandes

def cmd_tab_erase():            #--- ANNULER UNE PROCESSUS D'UNE COMMANDE AJOUTÉ
    for x in cmd_tab.get_children():
        cmd_tab.delete(x)
    cmd_cap['text'] = ''
    cmd_customer_label1['text'] = 'Client(s) existant(s)'
    cmd_customer_search.delete(0,len(cmd_customer_search.get()))
    cmd_customer_search['state'] = 'normal'
    cmd_customer_combo['state'] = 'readonly'
    cmd_customer_entry.delete(0,len(cmd_customer_entry.get()))
    cmd_customer_entry['state'] = 'normal'
    cmd_customer_ok['state'] = 'normal'
    cmd_tel_entry.delete(0,len(cmd_tel_entry.get()))
    cmd_tel_entry['state'] = 'disabled'
    cmd_tel_ok['state'] = 'disabled'
    cmd_email_entry.delete(0,len(cmd_email_entry.get()))
    cmd_email_entry['state'] = 'disabled'
    cmd_email_ok['state'] = 'disabled'
    cmd_range_combo['state'] = 'disabled'
    cmd_range_combo['values'] = ''
    cmd_product_combo['values']=''
    cmd_product_combo['state'] = 'disabled'
    cmd_unit_combo['values'] = ''
    cmd_unit_combo['state'] = 'disabled'
    cmd_submit['text'] = ''
    cmd_submit['state'] = 'disabled'
    cmd_cancel['text'] = ''
    cmd_cancel['state'] = 'disabled'
    cmd_register['text'] = ''
    cmd_register['state'] = 'disabled'
    cmd_msg['text'] = ''
    cmd_range_label['text'] = ''
    cmd_product_label['text'] = ''
    cmd_unit_label['text'] = ''
    #--------REINITIALISATION DES VALEURS DE LA COMMANDE
    global cmd_pr_list  #----Liste des produits déjà ajoutés
    cmd_pr_list = {}
    global cmd_pr_ids
    cmd_pr_ids = {}
    global cmd_un_list
    cmd_un_list = {}
    global cmd_ct_list
    cmd_ct_list = {}
    global nb_pr        #----INDEX Liste des produits déjà ajoutés
    nb_pr = 0
    global total_cos
    total_cos = 0
    global cmd_var
    cmd_var = {
        'customer':'',
        'tel':'',
        'email':'',
        'range':'',
        'product':'',
        'unit':'',
        'cost':'',
        }
    global cs
    cs = ''
    global tel
    tel = None
    global email
    email = ''
    global pr
    pr=''
    global rg
    rg=''
    global un
    un=''
    global ct
    ct=''
    global id
    id=0
    global id_last
    id_last = 0

def cmd_reset_product():                #--- RÉINITIALISER LES VALEURS D'UN PRODUIT NON AJOUTÉ                 
    cmd_customer_label1['text'] = 'Client(s) existant(s)'
    cmd_customer_search['state'] = 'normal'
    cmd_customer_combo['state'] = 'readonly'
    cmd_customer_entry['state'] = 'normal'
    cmd_customer_ok['state'] = 'normal'
    cmd_tel_entry['state'] = 'disabled'
    cmd_tel_ok['state'] = 'disabled'
    cmd_email_entry['state'] = 'disabled'
    cmd_email_ok['state'] = 'disabled'
    cmd_range_label['text'] = ''
    cmd_range_combo['state'] = 'disabled'
    cmd_range_combo['values'] = ''
    cmd_product_label['text'] = ''
    cmd_product_combo['values']=''
    cmd_product_combo['state'] = 'disabled'
    cmd_unit_label['text'] = ''
    cmd_unit_combo['values'] = ''
    cmd_unit_combo['state'] = 'disabled'
    cmd_submit['text'] = ''
    cmd_submit['state'] = 'disabled'
    cmd_msg['text'] = ''

def cmd_submiter():             #--- PRÉPARATION DES PRODUITS À SOUMETTRE
    #print(cmd_var)
    pr_chk = 0
    global cmd_pr_list  #----Liste des produits déjà ajoutés
    for chk in cmd_pr_list.values():
        #print(chk)
        if chk == pr :
            pr_chk +=1
            break
    if pr_chk == 0:
        conn = sqlite3.connect(db_path)
        cur = conn.cursor()
        select_id = cur.execute('SELECT id_product FROM products WHERE name_product = (?)',(pr,))
        select_id = select_id.fetchall()
        add_id = int()
        for row in select_id:
            add_id = int(row[0])
        cur.close()
        conn.close()
        global cmd_data
        global cmd_pr_ids   #----Liste des identifiants des produits déjà ajoutés
        global cmd_un_list  #----Liste des unités des produits déjà ajoutés
        global cmd_ct_list  #----Liste des coût des produits déjà ajoutés
        global nb_pr        #----INDEX Liste des produits déjà ajoutés
        cos = ct * un #---Montant du produit
        cmd_data = [un,nr,pr,cos]
        global total_cos
        total_cos += cos
        cmd_pr_ids [nb_pr] = add_id
        cmd_pr_list [nb_pr] = pr
        cmd_un_list [nb_pr] = un
        cmd_ct_list [nb_pr] = cos
        nb_pr +=1
        
        cmd_tab.insert('', END, values = cmd_data)
        cmd_msg['text'] = '{0} {1} - {2} ajouté(s) ! \n Montant Total de la commande: {3}'.format(un,nr,pr,total_cos)   
        cmd_cancel['text'] = 'Annuler la commande'
        cmd_cancel['state'] = 'normal'
        cmd_register['text'] = 'Enregistrer la commande'
        cmd_register['state'] = 'normal'
        cmd_cap['text']= 'Commande de ' + cs + ' en cours...'
    else:
        cmd_msg['text'] = 'Produit déjà ajouté'

def cmd_button_submit(event):   #--- ACTIVATION DU BOUTON D'AJOUT D'UN PRODUIT À COMMANDE
    global cmd_msg
    global un
    un = int(cmd_unit_combo.get())
    global cmd_var
    cmd_var['unit']=un
    cmd_range_combo['state'] = 'normal'
    cmd_submit['text'] = 'Ajouter'
    cmd_submit['state'] = 'normal'
    cmd_msg['text'] = ''
    
def cmd_select_unit(event):     #--- SÉLECTIONNER LE NOMBRE DU PRODUIT À COMMANDE
    global pr
    pr = str(cmd_product_combo.get())
    global cmd_var
    cmd_var['product']=pr
    cmd_submit['state'] = 'disabled'
    cmd_unit_label['text'] = 'Unité(s) commandée(s)'
    conn = sqlite3.connect(db_path)
    cur1 = conn.cursor()
    select_unit = cur1.execute('SELECT unit FROM products WHERE name_product = ?',(pr,))
    units=select_unit.fetchall()
    cur1.close()
    list1 = []  #-----Liste numérique de la Quantité du produit sélectionné
    unit = {}   #---Tableau de recupération du resultat
    un = int()  #--Convertion resultat en entier
    unit = units[0]
    un = unit[0]
    c=1
    while c <= un:
        list1.append(c)
        c+=1
    global cmd_unit_combo
    cmd_unit_combo['values'] = list1
    cmd_unit_combo['state'] = 'readonly'
    cur2 = conn.cursor()
    select_cost = cur2.execute('SELECT cost FROM products WHERE name_product = ?',(pr,))
    costs=select_cost.fetchall()
    cost = {}   #---Tableau de recupération du resultat
    cost = costs[0]
    cur2.close()
    conn.close()
    global ct
    ct = int()  #--Convertion resultat en entier
    ct = cost[0]
    cmd_var['cost'] = ct
    cmd_msg['text'] = 'Prix : {0} /par unité '.format(ct)
    
def cmd_select_product(event):  #--- SÉLECTIONNER UN PRODUIT À COMMANDE
    global nr
    nr = cmd_range_combo.get()
    global cmd_var
    cmd_var['range']=nr
    cmd_unit_combo['state'] = 'disabled'
    cmd_submit['state'] = 'disabled'
    conn = sqlite3.connect(db_path)
    cur2 = conn.cursor()
    list2 = []
    select2 = cur2.execute("SELECT name_product FROM products WHERE name_range = ? AND deleted = 0 ORDER BY name_product ASC",(nr,))
    select2 = select2.fetchall() 
    for row in select2:
        list2.append(row[0])
    cur2.close()
    conn.close()
    cmd_product_label['text'] = 'Choisir un produit'
    global cmd_proudct_combo
    cmd_product_combo['values'] = list2
    cmd_product_combo['state'] = 'readonly'
    cmd_msg['text'] = ''
    
def cmd_select_range2(event):   #--- SÉLECTIONNER LA CATÉGORIE DU PRODUIT À COMMANDE POUR UN CLIENT EXISTANT
    #cmd_msg['text'] = cmd_customer_combo.get()
    css = cmd_customer_combo.get().strip()
    global id
    # Récupération des premiers chiffres numériques de css
    id = extract_first_digits(css)
    if id is not None:
        conn = sqlite3.connect(db_path)
        cur0 = conn.cursor()
        # Récupérer les infos du client existant
        select = cur0.execute('SELECT name, phone, email FROM customers WHERE id = (?)',(id,))
        select = select.fetchone()
        list = []
        list.append(select[0])
        list.append(select[1])
        list.append(select[2])
        cur0.close()
        conn.close()
        global cs, tel, email
        cs = str(list[0])
        cs = cs.strip() 
        if list[1] != None:
            tel = int(list[1])
        else:
            tel = None
        email = str(list[2])  
        if cs == '' or cs[0].isdigit():
            cmd_msg['text'] = 'Nom du client sélectionné invalide'
        else:
            global cmd_var
            cmd_var['customer']=cs
            cmd_var['tel'] = tel
            cmd_var['email'] = email
            cmd_range_label['text']='Choisir une catégorie'
            cmd_range_label['state'] = "disabled"
            conn = sqlite3.connect(db_path)
            cur1 = conn.cursor()
            select1 = cur1.execute("SELECT name_range FROM ranges WHERE deleted = 0 ORDER BY name_range ASC")
            list1 = []
            for row in select1:
                list1.append(row)
            cur1.close()
            conn.close()
            cmd_range_combo['values'] = list1
            cmd_range_combo['state'] = 'readonly'
            cmd_customer_entry.delete(0, len(cmd_customer_entry.get()))
            cmd_customer_entry['state'] = 'disabled' 
            cmd_customer_search['state'] = 'disabled'
            cmd_customer_combo['state'] = 'disabled'
            cmd_customer_ok['state'] = 'disabled'
            cmd_tel_entry.delete(0, len(cmd_tel_entry.get()))
            cmd_tel_entry['state'] = 'disabled'
            cmd_tel_ok['state'] = 'disabled'
            cmd_email_entry.delete(0, len(cmd_email_entry.get()))
            cmd_email_entry['state'] = 'disabled'
            cmd_email_ok['state'] = 'disabled'
            cmd_msg['text'] = ''
            cmd_cap['text']= 'Commande de ' + cs + ' en cours...'
            cs_exists = True
    else:
        cmd_msg['text'] = 'Erreur d\'identification'
        
def cmd_select_range():         #--- SÉLECTIONNER LA CATÉGORIE DU PRODUIT À COMMANDE POUR UN NOUVEAU CLIENT
    global cs
    cs = cmd_customer_entry.get().strip()
    cs = cs.title()
    if cs == '':
        cmd_msg['text'] = 'Renseignez le champs : \n Nom Complet du client s\'il vous plaît.'
    elif cs.isdigit() :
        cmd_msg['text'] ='Entrez une valeur non numérique.'
    elif cs[0].isdigit():
         cmd_msg['text'] ='Le nom ne doit pas commecé par un chiffre.'
    elif len(cs) <= 2:
        cmd_msg['text'] ='Ce nom est trop court.'
    else:
        global cmd_var
        cmd_var['customer']=cs
        cmd_range_label['text']='Choisir une catégorie'
        conn = sqlite3.connect(db_path)
        cur1 = conn.cursor()
        select1 = cur1.execute("SELECT name_range FROM ranges WHERE deleted = 0 ORDER BY name_range ASC")
        list1 = []
        for row in select1:
            list1.append(row)
        cur1.close()
        conn.close()
        cmd_range_combo['values'] = list1
        cmd_range_combo['state'] = 'readonly'
        cmd_customer_entry['state'] = 'disabled'
        cmd_customer_ok['state'] = 'disabled'
        cmd_tel_entry['state'] = 'normal'
        cmd_tel_ok['state'] = 'normal'
        cmd_email_entry['state'] = 'normal'
        cmd_email_ok['state'] = 'normal'
        cmd_customer_search.delete(0, len(cmd_customer_search.get()))
        cmd_customer_search['state'] = 'disabled'
        cmd_customer_combo['state'] = 'disabled'
        cmd_msg['text'] = '[Important] Pour bien identifier le client, \n ajouter son numéro de téléphone \n et/ou adresse email '
        cmd_cap['text']= 'Commande de ' + cs + ' en cours...'
        global cs_exists
        cs_exists = False
        
def cmd_add_tel():              #--- AJOUTER UN NUMÉRO DE TÉLÉPHONE POUR UN NOUVEAU CLIENT
    global tel
    tel = cmd_tel_entry.get().strip()
    conn = sqlite3.connect(db_path)
    cur2 = conn.cursor()
    select3 = cur2.execute("SELECT name, phone FROM customers WHERE  phone = (?) ",(tel,))
    select3 = select3.fetchall()
    ck_cs = ''
    ck2 = None
    for row in select3:
        ck_cs = row[0].strip()
        ck2 = int()
        ck2 = row[1]
    cur2.close()
    conn.close()
    # Validation du numéro de tél
    if tel.strip() == '':
        cmd_msg['text'] = "Vous n'avez pas saisie de numéro de téléphone"
    elif not tel.strip().isdigit():
        cmd_msg['text'] = 'Numéro de téléphone invalide. \n Entrez une valeur numérique \n Exemple: 00221776647080'
    elif (ck2 is not None) & (ck_cs != cs ):
        cmd_msg['text'] = 'Le numéro de téléphone {0} \n apppartient au client {1}'.format(tel,ck_cs)
    else:
        global cmd_var
        cmd_var['tel'] = tel
        cmd_tel_entry['state'] = 'disabled'
        cmd_tel_ok['state'] = 'disabled'
        cmd_msg['text'] = ''
        
def cmd_add_email():            #--- AJOUTER UNE ADRESSE EMAIL POUR UN NOUVEAU CLIENT
    global email
    email = cmd_email_entry.get().strip()
    conn = sqlite3.connect(db_path)
    cur2 = conn.cursor()               
    select2 = cur2.execute("SELECT name, email FROM customers WHERE email = (?) ",(email,))
    select2 = select2.fetchall()
    ck_cs = ''
    ck2 = ''
    for row in select2:
        ck_cs = row[0].strip()
        ck2 = row[1]
    cur2.close()
    conn.close()
    if (ck2 != '') & (ck_cs != cs):
        cmd_msg['text'] = 'L\'adresse email {0} \n appartient au client {1}'.format(email, ck_cs)
    elif (email.strip() == ''):
        cmd_msg['text'] = 'Vous n\'avez pas saisie d\'adresse email .'
    elif not validate_email(email.strip()):
        cmd_msg['text'] = 'Format d\'adresse email invalide.\n (Exemple d\'adresse valide: shop2022@mail.sn)'
    else:
        global cmd_var
        cmd_var['email'] = email
        cmd_email_entry['state'] = 'disabled'
        cmd_email_ok['state'] = 'disabled'

def cmd_list_customers(event):  #--- LISTER LES CLIENTS DANS LA LISTE DE RECHERCHE DÉROULANTE
    ch = cmd_customer_search.get()
    global cmd_customer_combo
    list = []
    if ch.strip() == '':
        cmd_customer_label1['text'] = 'Listes des clients'
        conn = sqlite3.connect(db_path)
        cur = conn.cursor()
        select = cur.execute('SELECT id,name, phone, email FROM customers WHERE deleted = 0')
        select = select.fetchall()
        for row in select:
            list.append('{0} | {1} | {2} | {3}'.format(row[0],row[1],row[2],row[3],) )  
        cmd_customer_combo['values'] = list
        cur.close()
        conn.close()
    else:
        cmd_customer_label1['text'] = 'Client(s) trouvé(s)'
        conn = sqlite3.connect(db_path)
        cur = conn.cursor()
        chs = "{0}%".format(ch)
        select = cur.execute('SELECT id,name, phone, email FROM customers WHERE name LIKE (?) OR phone LIKE (?) OR email LIKE (?) AND deleted = 0',(chs,chs,chs,))
        for row in select:
            list.append('{0} | {1} | {2} | {3}'.format(row[0],row[1],row[2],row[3],))
        cur.close()
        conn.close()
        cmd_customer_combo['values'] = list
        
#=======================================================================================
#-------------FONCTIONS D'AJOUT DES PRODUITS
#=======================================================================================
def pr_reset_product():        #----- INITIALISATION DU PROCESSUS D'AJOUT
    pr_add_choice1['state']='normal'
    pr_add_choice1['bg']='skyblue'
    pr_add_choice2['state']='normal'
    pr_add_choice2['bg']='skyblue'
    pr_product_label['text'] = ''
    pr_product_entry['state'] = 'disabled'
    pr_product_combo['state'] = 'disabled'
    pr_range_label['text'] = ''
    pr_range_combo['state'] = 'disabled'
    pr_unit_label['text'] = ''
    pr_unit_combo['state'] ='disabled'
    pr_cost_label['text'] = ''
    pr_cost_entry['state'] ='disabled'
    pr_submit['state']='disabled'
    global pr
    pr_pr=''
    global rg
    pr_rg=''
    global un
    pr_un=''
    global ct
    pr_ct=''
    global pr_add_choice
    pr_add_choice = ''

def pr_submit_product():       #----- ENREGISTREMENT DU PRODUIT
    mydatetime=datetime.now()
    global pr_pr
    global pr_rg
    global pr_un
    global pr_ct
    global pr_msg
    global pr_add_choice        
    pr_un = pr_unit_combo.get()
    pr_ct = pr_cost_entry.get()
    conn = sqlite3.connect(db_path)
    cur1 = conn.cursor()
    cur2 = conn.cursor()
    cur3 = conn.cursor()
    select = cur1.execute("SELECT * FROM products WHERE name_range = (?) AND name_product = (?) ",(pr_rg,pr_pr,))
    try:
        pr_ct = int(pr_ct) #-------------- VÉRIFICATION DU COÛT (NUMERIQUE)
        pr_un = int(pr_un)
        global pr_var
        pr_var['unit']=pr_un
        pr_var['cost']=pr_ct
        print(pr_var)
        if len(select.fetchall()) == 0:
            #---Insert new product
            pr_pr = pr_pr.capitalize() # Première lettre en majuscule
            insert = cur2.execute("INSERT INTO products (name_product,name_range,cost,unit,date_add) VALUES (?, ?, ?, ?, datetime('now'))  ",(pr_pr,pr_rg,pr_ct,pr_un))
            conn.commit()
            conn.close()
            txt = '{0} {1} ajouté(s) à votre catégorie de produit {2} (Voir liste des produits)'.format(pr_un,pr_pr,pr_rg)
            pr_msg['text'] = txt
            alert_msg['text'] = "Dernière action :" + txt
            alert_msg['bg'] = bg_success
            close_alert['image'] = close_ico
        else:
            select2 = cur2.execute("SELECT unit FROM products WHERE name_product = (?) AND name_range = (?) ",(pr_pr,pr_rg,))
            old_un =select2.fetchone()
            new_un = old_un[0]  # Ancienne quantité
            new_un = int(pr_un) # Nouvelle quantité sans incrément
            
            #------Update units
            pr_dt = mydatetime
            update = cur3.execute("UPDATE products SET unit = (?) ,cost = (?), deleted = (?) WHERE name_product = (?) ",(new_un,pr_ct,0,pr_pr,))
            conn.commit()
            conn.close()
            pr_msg['text'] = 'Le produit {0} a été mis à jour! (Quantité stockéé: {1} / Prix: {2})'.format(pr_pr,new_un,pr_ct)
        #-------Rédésactivation des champs de saisie 
        products_display()  # Actualisation de l'affichage dans le tableau
        pr_submit['state'] ='disabled'
        pr_add_choice1['state']='normal'
        pr_add_choice2['state']='normal'  
        pr_product_label['text'] = ''
        pr_product_entry['state'] = 'disabled'
        pr_product_combo['state'] = 'disabled'      
        pr_range_label['text'] = ''
        pr_range_combo['state'] = 'disabled'
        pr_unit_label['text'] = ''
        pr_unit_combo['state'] ='disabled'
        pr_cost_label['text'] = ''
        pr_cost_entry['state'] = 'disabled'
        pr_pr=''
        pr_rg=''
        pr_un=''
        pr_ct=''
        pr_add_choice = ''
    except ValueError:
        msg='Entrez un prix valide SVP (doit être une valeur numérique)'
        #print(msg)
        pr_msg['text'] = msg
    
def pr_select_unit(event):      #----- SELECTION DU NOMBRE DE PRODUIT À AJOUTER
    global pr_var
    global pr_rg
    pr_rg = pr_range_combo.get()
    global pr_unit_combo
    global pr_cost_entry
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    select = cur.execute("SELECT name_range,unit,cost FROM products WHERE LOWER(name_product) = (?)",(pr_pr.lower(),))
    select = select.fetchall()
    is_this = 0
    rg_geted=''
    un_geted = 0
    ct_geted = 0
    for row in select:
        if (row[0] != '') & (row[0] == pr_rg):
            rg_geted = row[0]
            un_geted = int(row[1])
            ct_geted = row[2]
            is_this = 1
            break
        elif (row[0] != '') & (row[0] != pr_rg):
            rg_geted = row[0]
            is_this = 2
            break
    if is_this == 2:
        pr_msg['text'] = 'Ce produit appartient à la Catégorie {}'.format(rg_geted)
    elif is_this == 1:
        pr_msg['text'] = 'Quantité actuel de ce produit : {0} \n Coût actuel de ce produit : {1}'.format(un_geted, ct_geted)
        c = 1
        d = un_geted + 50
        list3 = []
        while c <= d :
            list3.append(c)
            c+=1
        pr_product_entry['state'] = 'disabled'
        pr_range_combo['state'] = 'disabled'
        pr_var['range']=pr_rg
        pr_unit_label['text'] = 'Quantité de stock' 
        pr_unit_combo['values'] = list3
        pr_unit_combo.current(un_geted - 1 if un_geted > 0 else 0)
        pr_unit_combo['state'] ='readonly'
        pr_cost_label['text'] = 'Coût du produit' 
        pr_cost_entry['state'] = 'normal'
        pr_submit['state']='normal'
        pr_cost_entry.delete(0, END)
        pr_cost_entry.insert(0, ct_geted)
    else:
        pr_msg['text'] = ''
        pr_product_entry['state'] = 'disabled'
        pr_range_combo['state'] = 'disabled'
        pr_var['range']=pr_rg
        pr_unit_label['text'] = 'Quantité de stock' 
        list3 = list(range(1,25))
        pr_unit_combo['values'] = list3
        pr_unit_combo.current(0)
        pr_unit_combo['state'] ='readonly'  
        pr_cost_label['text'] = 'Coût du produit' 
        pr_cost_entry['state'] = 'normal'
        pr_cost_entry.delete(0, END)
        pr_submit['state']='normal'
    
def pr_select_range(event):     #----- SELECTION DE LA CATÉGORIE D'APPARTENANCE DU PRODUIT
    global pr_pr
    if pr_add_choice == 'a' :
        pr_pr = pr_product_entry.get()
    elif pr_add_choice == 'b' :
        pr_pr = pr_product_combo.get()
    else: 
        pr_pr = ''
    if pr_pr.strip() == '' :
        pr_msg['text'] = 'Entrer un nom de produit SVP'
    else:
        global pr_var
        pr_var['product']=pr_pr
        conn = sqlite3.connect(db_path)
        cur1 = conn.cursor()
        if pr_add_choice == 'a':
            select1 = cur1.execute("SELECT name_range FROM ranges ORDER BY name_range ASC")
        else:
            select1 = cur1.execute("SELECT ranges.name_range FROM ranges, products \
                                    WHERE ranges.name_range=products.name_range \
                                   AND products.name_product = (?) ",(pr_pr,))
        list1 = []
        for row in select1:
            list1.append(row)
        global pr_range_combo
        pr_range_label['text'] = "Catégorie du produit"
        pr_range_combo['state'] = 'readonly'
        pr_range_combo['values'] = list1
        pr_product_entry['state'] = 'disabled'
        pr_product_combo['state'] = 'disabled'

def pr_list_products(event):    #---- ACTUALISATION LISTE DES PRODUITS EXISTANTS
    connp = sqlite3.connect(db_path)
    curp = connp.cursor()
    selectp = curp.execute("SELECT name_product FROM products WHERE deleted = 0 ORDER BY name_product ASC")
    listp = []
    for row in selectp:
        listp.append(row[0])
    pr_product_combo['values'] = listp
    connp.commit()
    connp.close()

def pr_add_product():           #----- OPTION D'AJOUT D'UN PRODUIT
    pr_add_choice1['state']='disabled'
    pr_add_choice1['bg']='blueviolet'
    pr_add_choice2['state']='normal'
    pr_add_choice2['bg']='skyblue'
    pr_product_label['text'] = 'Nom du produit'
    global pr_product_combo
    pr_product_combo['state'] = 'disabled'
    global pr_add_choice
    pr_add_choice = 'a'     #----Choix d'ajouter un nouveau Produit
    global pr_product_entry
    pr_product_entry['state'] = 'normal'
    pr_range_label['text'] = ''
    pr_range_combo['state'] = 'disabled'
    pr_unit_label['text'] = ''
    pr_unit_combo['state'] ='disabled'
    pr_cost_label['text'] = ''
    pr_cost_entry['state'] = 'disabled'
    pr_submit['state']='disabled'
    pr_pr=''
    pr_rg=''
    pr_un=''
    pr_ct=''


def pr_new_product():           #----- OPTION D'AJOUT D'UNITÉS À UN PRODUIT EXISTANT
    pr_add_choice2['state']='disabled'
    pr_add_choice2['bg']='blueviolet'
    pr_add_choice1['state']='normal'
    pr_add_choice1['bg']='skyblue'   
    pr_product_label['text'] = 'Nom du produit'
    global pr_product_entry 
    pr_product_entry['state'] = 'disabled'
    global pr_product_combo
    pr_product_combo['state'] = 'readonly'  
    global pr_add_choice
    pr_add_choice = 'b' #----Choix d'ajouter un Produit existant  
    pr_range_label['text'] = ''
    pr_range_combo['state'] = 'disabled'
    pr_unit_label['text'] = ''
    pr_unit_combo['state'] ='disabled'
    pr_cost_label['text'] = ''
    pr_cost_entry['state'] = 'disabled'
    pr_submit['state']='disabled'
    pr_pr=''
    pr_rg=''
    pr_un=''
    pr_ct=''

#=======================================================================================
#-------------FONCTIONS DE GESTION DES CATÉGORIES DE PRODUITS
#=======================================================================================
def add_range():            #----- AJOUTER UNE CATÉGORIE
    global add_rg
    add_rg = range_entry.get().lower().strip()

    # Connexion à la base de données
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    # Vérifier si la catégorie de produit existe et n'est pas supprimée (deleted=0)
    verify = cur.execute("SELECT * FROM ranges WHERE LOWER(name_range) = ? AND deleted = 0", (add_rg,))
    exists_and_not_deleted = verify.fetchone()

    # Vérifier si la catégorie de produit existe mais est supprimée (deleted=1)
    verify_deleted = cur.execute("SELECT * FROM ranges WHERE name_range = ? AND deleted = 1", (add_rg,))
    deleted = verify_deleted.fetchone()

    if add_rg.strip() == '':
        txt = 'Entrez une valeur NON NULL svp'
        add_msg['text'] = txt
    elif exists_and_not_deleted:
        txt = 'La catégorie de produit {} existe déjà.'.format(add_rg)
        add_msg['text'] = txt
    elif deleted:
        # Si la catégorie existe mais est supprimée, la réactiver (deleted=0)
        try:
            cur.execute("UPDATE ranges SET deleted = 0 WHERE name_range = ?", (add_rg,))
            cur.execute("UPDATE products SET deleted = 0 WHERE name_range = ? AND unit > 0", (add_rg,))
            conn.commit()
            txt = 'La catégorie de produit {} a été réactivée!'.format(add_rg)
            add_msg['text'] = txt
        except Exception as e:
            txt = "Erreur lors de la réactivation de la catégorie {} : {}".format(add_rg, e)
            add_msg['text'] = txt
    else:
        # Si la catégorie n'existe pas du tout, l'ajouter à la base de données
        try:
            cur.execute("INSERT INTO ranges (name_range) VALUES (?)", (add_rg,))
            conn.commit()
            txt = 'La catégorie de produit {} a été ajoutée!'.format(add_rg)
            add_msg['text'] = txt
            # Reste du traitement pour une nouvelle catégorie...
        except Exception as e:
            txt = "Erreur lors de l'ajout de la catégorie {} : {}".format(add_rg, e)
            add_msg['text'] = txt

    # Fermeture des connexions et du curseur
    cur.close()
    conn.close()
    products_display() # Actualisation & Affichage du tableau des produits

def delete_range():         #----- SUPPRESSION DE CATÉGORIE
    conn = sqlite3.connect(db_path)
    cur6 = conn.cursor()
    cur7 = conn.cursor()
    delete_product = cur6.execute("UPDATE products SET deleted = 1 WHERE name_range = (?) ",(rg_del,))
    delete_range = cur7.execute("UPDATE ranges SET deleted = 1 WHERE name_range = (?) ",(rg_del,))
    conn.commit()
    conn.close()
    txt = 'La catégorie de produit {0} a été supprimé'.format(rg_del)
    modify_msg['text']= txt
    range_mod_conf['text']=''
    range_mod_conf['command']=''
    range_no_conf['text']=''
    range_no_conf['command']=''
    range_combo2['state'] = 'readonly'
    range_modify2['state'] = 'normal'
    range_del2['state'] = 'normal'
    alert_msg['text'] = "Dernière action :" + txt
    alert_msg['bg'] = bg_success
    close_alert['image'] = close_ico

    products_display() # Actualisation & Affichage du tableau des produits

def ask_delete_range() :    #----- DEMANDE DE SUPPRESSION D'UNE CATÉGORIE
    range_combo2['state'] = 'disabled'
    modify_lab['text']=''
    modify_en['state']='disabled'
    global rg_del
    rg_del = range_combo2.get()
    modify_msg['text']='Supprimer la catégorie de produit {0} ? \n !! Attention les produits associés seront aussi supprimés'.format(rg_del)
    range_mod_conf['text']='Confirmer'
    range_mod_conf['command']=delete_range 
    range_no_conf['text']='Annuler'
    range_no_conf['command']=no_modify_range
    range_modify2['state'] = 'disabled'
    range_del2['state'] = 'disabled'
    
def modify_range():         #----- MODIFICATION DE CATÉGORIE
    rg_new = modify_en.get()
    conn = sqlite3.connect(db_path)
    cur8 = conn.cursor()
    cur9 = conn.cursor()
    update_product = cur8.execute("UPDATE products SET name_range=(?) WHERE name_range = (?) ",(rg_new,rg_mod,))
    update_range = cur8.execute("UPDATE ranges SET name_range = (?) WHERE name_range = (?) ",(rg_new,rg_mod,))
    conn.commit()
    conn.close()
    range_combo2['state'] = 'readonly'
    modify_lab['text']=''
    modify_en['state']='disabled'
    range_mod_conf['text']=''
    range_mod_conf['command']=''
    range_no_conf['text']=''
    range_no_conf['command']=''
    range_modify2['state'] = 'normal'
    range_del2['state'] = 'normal'
    txt = 'La catégorie de produit {0} a été modifié en {1}'.format(rg_mod,rg_new)
    modify_msg['text'] = txt
    alert_msg['text'] = "Dernière action :" + txt
    alert_msg['bg'] = bg_success
    close_alert['image'] = close_ico

    products_display() # Actualisation & Affichage du tableau des produits

def no_modify_range():      #----- ANNULER LA MODIFICATION DE CATÉGORIE
    range_combo2['state'] = 'readonly'
    modify_lab['text']=''
    modify_en['state']='disabled'
    range_mod_conf['text']=''
    range_mod_conf['command']=''
    range_no_conf['command']=''
    range_no_conf['text']=''
    modify_msg['text']=''
    range_modify2['state'] = 'normal'
    range_del2['state'] = 'normal'
    
def ask_modify_range():     #----- DEMANDE DE MODIFICATION D'UNE CATÉGORIE
    global rg_mod
    rg_mod = range_combo2.get()
    range_combo2['state'] = 'disabled'
    modify_lab['text']='Entrer nouveau nom'
    modify_en['state']='normal'
    range_mod_conf['text']='Enregistrer'
    range_mod_conf['command']=modify_range
    range_no_conf['text']='Annuler'
    range_no_conf['command']=no_modify_range
    range_modify2['state'] = 'disabled'
    range_del2['state'] = 'disabled'

def list_ranges(event):     #----- MAJ LISTE D'ROULANTE DES CATÉGORIES DE PRODUIT
    conn = sqlite3.connect(db_path)
    cur5 = conn.cursor()
    select5 = cur5.execute("SELECT name_range FROM ranges WHERE deleted = 0 ORDER BY name_range ASC")
    list5 = []
    for row in select5:
        list5.append(row)
    conn.close()
    global range_combo2
    range_combo2['values'] = list5
    #range_combo2.current(0)



#----------------------------------------------------------------------------
#--VARIABLES GLOBALES POUR LES FONCTIONS
#----------------------------------------------------------------------------
#-----INFORMATIONS DE L'ENTREPRISE
enterprise = {'name':'SAMA SHOP (BOUTIQGUE)',
              'phone': 221776647080,
              'email':'alioumbengue2828@gmail.com',
              'from':'Sénégal / Dakar / Pikine / Route des Niayes / Plle n°: 7797',
              'password': 'ss2025',
              'tva': 0,
              'frais-sup': 0,
              'devise': 'Francs CFA'}

#---Dictionnaire des noms de profile
profile = {1: ''}
#---Background de la barre d'alert
bg_success = 'yellowgreen' 
bg_secondary = 'yellow'
bg_fail = "red"
bg_primary = "white"
#-- Variable de dimentionnement de la couverture
cover_x = 0     
cover_y = 70
cover_w = 700
cover_h = 420
#-- Variable de date
mydatetime=datetime.now()
mydate=datetime.now().date()
myyear = mydate.year
mymouth = mydate.month
# Traduction du mois en format lisible
month_names = [
    'janvier', 'février', 'mars', 'avril', 'mai', 'juin',
    'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre'
]

#-------------------------------------------------------------
#   GESTION DES RÉPERTOIRES DES FICHIERS MODIFIABLES
#-------------------------------------------------------------
#------- Gestion des images produits et clients
# Déterminer le répertoire d'application selon le système d'exploitation
if os.name == 'nt':  # Si c'est Windows
    app_data_dir = os.path.join(os.getenv('APPDATA'), 'samashop')
else:  # Si c'est Linux ou un autre système
    app_data_dir = os.path.join(os.path.expanduser('~'), '.local', 'share', 'samashop')

# Créer le répertoire s'il n'existe pas déjà
os.makedirs(app_data_dir, exist_ok=True)

# Répertoire pour les fichiers d'images
app_data_img_dir = os.path.join(app_data_dir, 'files', 'img')

# Répertoire pour les images des clients
customers_img_dir = os.path.join(app_data_img_dir, 'customers')
# Répertoire pour les images des produits
products_img_dir = os.path.join(app_data_img_dir, 'products')

# Créer les répertoires s'ils n'existent pas encore
os.makedirs(customers_img_dir, exist_ok=True)
os.makedirs(products_img_dir, exist_ok=True)

#------- Gestion des papier d'impression
# Chemins vers les fichiers d'impression
# Détection du répertoire de base pour les factures
# Par exemple, le dossier 'Documents' de l'utilisateur
user_documents = str(Path.home() / "Documents")

# Création du chemin pour 'samashop/factures' dans le dossier Documents
invoices_dir = os.path.join(user_documents, "samashop", "factures")

# Si le répertoire n'existe pas, le créer
if not os.path.exists(invoices_dir):
    os.makedirs(invoices_dir)

# Chemins vers les fichiers d'impression (factures)
old_text_file_path = os.path.join(invoices_dir, 'facture.txt')
old_excel_file_path = os.path.join(invoices_dir, 'facture.xlsx')

# Chemins vers les fichiers d'impression de réserve
new_text_file_path = resource_path('files/doc/papers/facture.txt')
new_excel_file_path = resource_path('files/doc/papers/facture.xlsx')

#================================================================================
#------------------------------------  CRÉATION ET PARAMÉTRAGE DE L'INTERFACE
#================================================================================
root = tk.Tk() 
root.title("Gestionnaire de Boutique Intelligente")
root.geometry("1200x600")
root.resizable(False,False )
        
#================================================================================
#-----------------------------------   GESTION DES IMAGES
#================================================================================
#-------Logo de l'application
ss_img = resource_path("files/img/icones/logo.png")
ss_load = Image.open(ss_img)
ss_load.thumbnail((20, 20))
ss_ico = ImageTk.PhotoImage(ss_load)
#-------Images pour cacher voir mot de passe
hide_img= resource_path("files/img/pass/hide.png")
view_img= resource_path("files/img/pass/view.png")
hide_load=Image.open(hide_img)
view_load=Image.open(view_img)
hide_load.thumbnail((40, 30))
view_load.thumbnail((40, 30))
hide = ImageTk.PhotoImage(hide_load)
view = ImageTk.PhotoImage(view_load)
#---Icône en haut de la fenêtre principal
ico_path = resource_path("files/img/icones/logo.png")
ico = PhotoImage(file = ico_path) 
root.iconphoto(False, ss_ico)
#-------- Icône Bouton fermeture de la barre d'alert
close_img = resource_path("files/img/icones/del.png")
close_load = Image.open(close_img)
close_load.thumbnail((20, 20))
close_ico = ImageTk.PhotoImage(close_load)
#----- Icône Bouton déconnexion
dis_file = resource_path("files/img/icones/disconnect.png")
dis_load = Image.open(dis_file)
dis_load.thumbnail((120,40))
disconnect = ImageTk.PhotoImage(dis_load)
#----- Icône Bouton close de la commande enregistrée
close_cmd_file = resource_path("files/img/icones/close.png")
close_cmd_load = Image.open(close_cmd_file)
close_cmd_load.thumbnail((120,40))
close_cmd = ImageTk.PhotoImage(close_cmd_load)
#--Image d'attente (Si aucun produit, client ou commande n'est sélectionné)
file_wait = resource_path("files/img/covers/default/cover00.png")
load_file_wait = Image.open(file_wait)
load_file_wait.thumbnail((100, 100))
img_file_wait = ImageTk.PhotoImage(load_file_wait)
#-----Image (OK) de la commande livrée
ok_file = resource_path("files/img/orders/ok.png")
ok_file_load = Image.open(ok_file)
ok_file_load.thumbnail((40,40))
img_ok = ImageTk.PhotoImage(ok_file_load)
#-----Photo de couverture
n = 0
cover_path = resource_path("files/img/covers/default/cover{0}.png".format(n))
cover=PhotoImage(file = cover_path)
#-----Images par defaut
default_profile = resource_path("files/img/customers/default/profile.jpg")
default_cover = resource_path("files/img/covers/default/cover.png")
default_product = resource_path("files/img/products/default/product.jpg")
#------- Icône affichages listes des meilleurs produit mensuels
stat_img = resource_path("files/img/icones/stat_ico.png")
stat_load = Image.open(stat_img)
stat_load.thumbnail((20, 20))
stat_ico = ImageTk.PhotoImage(stat_load)
#================================================================================
#-----------------------------------    GRAND TITRE DE L'APPLICATION
#================================================================================
lab_head = tk.Label(root ,text="Sama Shop", width = 1200,bd=9,relief=GROOVE, \
                    font=("Wide latin",19,"bold"),bg="white", fg = "blue").pack()

#================================================================================
#----------------------------------- BARE D'ALERT -------------------------------
#================================================================================
alert_msg = tk.Label(root, text="...", font = ("Times new roman" , 10),anchor='w')
alert_msg.place(x=0,y=45,width = 1180)
close_alert = tk.Button(root, image = close_ico, width = 15, height = 15, \
                        bg = 'white', command = alert_close)
close_alert.place(x=1180,y=45)

#================================================================================
#------ CRÉATION DES PAGES EN ONGLETS ACCUEIL / COMMANDES / CATÉGORIES / PRODUITS
#================================================================================
#---- Création de la page navigation
tab_control = ttk.Notebook(root)
#---- Création des cadres de navigation
tab0 = ttk.Frame(tab_control)
tab1 = ttk.Frame(tab_control)
tab2 = ttk.Frame(tab_control)
tab3 = ttk.Frame(tab_control)
#---- Ajout des titres des onglets et cadres à la page
tab_control.add(tab0, text='Accueil (F1)')
tab_control.add(tab1, text='Commandes (F2)')
tab_control.add(tab2, text='Produits (F3)')
tab_control.add(tab3, text='Catégories (F4)')
#---- Placement de la page navigation
tab_control.place(x=cover_x,y=cover_y, width = cover_w, height = cover_h)
#---- Insertion de la photo de couverture à la zone Accueil
lab_left = tk.Label(tab0,image=cover, bg="white").pack()
#------------------------------------------------------------------------------------------
#--------------------------     WIDGETS DE LA ZONE D'AJOUT DE NOUVELLE COMMANDE
#--------------------------    ET TABLEAU D'AFFICHAGE  DES COMMANDES EN COURS DE CRÉATION
#------------------------------------------------------------------------------------------
#--------- Variables d'éditions de commandes
cmd_var = {
    'customer':'',
    'tel':'',
    'email':'',
    'range':'',
    'product':'',
    'unit':'',
    'cost':'',
    }
cs = ''
tel = None
email = ''
pr = ''
rg = ''
un = 0
ct = ''
cs_exists = False
un = int()
cmd_data = []
nb_pr = 0
cmd_pr_list = {}
cmd_pr_ids = {}
cmd_un_list = {}
cmd_ct_list = {}
total_cos = 0
id = 0
id_last = 0
#-------- WIDGETS de création de commande
#--- Label: Entête
cmd_head = tk.Label(tab1, text='Ajouter une nouvelle commande', font=('times new roman', 22),bg='white', width=1000).pack()
#-------- WIDGETS de création de commande
#---CHAMP DE SAISIE: Recherche 
cmd_customer_search_lab=tk.Label(tab1,text='Rechercher un client',font=('times new roman',12), anchor='w')
cmd_customer_search_lab.place(x=0,y=40, width=150)
cmd_customer_search=tk.Entry(tab1,font=('times new roman',12))
cmd_customer_search.place(x=150,y=40, width=545)
#-------- WIDGETS de création de commande
#---LISTE DÉROULANTE: Résultat de recherche en liste déroulante
cmd_customer_label1=tk.Label(tab1,text='Client(s) existant(s)',font=('times new roman',12), anchor='w')
cmd_customer_label1.place(x=0,y=70, width=150)
cmd_customer_combo=ttk.Combobox(tab1,font=('times new roman',12), state='readonly')
cmd_customer_combo.place(x=150,y=70, width=545)
cmd_customer_combo.bind('<Enter>', cmd_list_customers)
cmd_customer_combo.bind('<KeyRelease>', cmd_list_customers)
cmd_customer_combo.bind('<<ComboboxSelected>>', cmd_select_range2)
#-------- WIDGETS de création de commande
#--- CHAMP DE SAISIE: Nom Complet
cmd_customer_label2 = tk.Label(tab1, text='Nom complet du client *', font=('times new roman',12), anchor='w')
cmd_customer_label2.place(x=0,y=100, width=150)
cmd_customer_entry=tk.Entry(tab1,font=('times new roman',12))
cmd_customer_entry.place(x=150,y=100,width=200)
cmd_customer_ok = tk.Button(tab1, text='OK', bg='blueviolet', fg='white', command = cmd_select_range)
cmd_customer_ok.place(x=320,y=100,width=30)
#-------- WIDGETS de création de commande
#--- CHAMP DE SAISIE: Téléphone
cmd_tel_label = tk.Label(tab1, text='N° Téléphone du client', font=('times new roman',12), anchor='w')
cmd_tel_label.place(x=0,y=130, width=150)
cmd_tel_entry = tk.Entry(tab1,font=('times new roman',12))
cmd_tel_entry.place(x=150,y=130,width=200)
cmd_tel_entry['state'] = 'disabled'
cmd_tel_ok = tk.Button(tab1, text='OK', bg='blueviolet', fg='white', command = cmd_add_tel)
cmd_tel_ok.place(x=320,y=130,width=30)
cmd_tel_ok['state'] = 'disabled'
#-------- WIDGETS de création de commande
#--- CHAMP DE SAISIE: Email
cmd_email_label = tk.Label(tab1, text='Email du client', font=('times new roman',12), anchor='w')
cmd_email_label.place(x=0,y=160, width=150)
cmd_email_entry = tk.Entry(tab1,font=('times new roman',12))
cmd_email_entry.place(x=150,y=160,width=200)
cmd_email_entry.bind('<Return>', cmd_select_range)
cmd_email_entry['state'] = 'disabled'
cmd_email_ok = tk.Button(tab1, text='OK', bg='blueviolet', fg='white', command = cmd_add_email)
cmd_email_ok.place(x=320,y=160,width=30)
cmd_email_ok['state'] = 'disabled'
#-------- WIDGETS de création de commande
#--- COMBO: Sélection de Catégorie de produit
cmd_range_label=tk.Label(tab1, text='',font=('times new roman',12), anchor='w')
cmd_range_label.place(x=0,y=190, width=150)    
cmd_range_combo=ttk.Combobox(tab1,value='',font=('times new roman',12))
cmd_range_combo.bind('<<ComboboxSelected>>',cmd_select_product)
cmd_range_combo.place(x=150,y=190,width=200)
cmd_range_combo['state'] = 'disabled'
#-------- WIDGETS de création de commande
#--- COMBO: Sélection de produit
cmd_product_label=tk.Label(tab1,font=('times new roman',12), anchor='w')
cmd_product_label.place(x=0,y=220, width=150)
cmd_product_combo=ttk.Combobox(tab1,value='',font=('times new roman',12))
cmd_product_combo.bind('<<ComboboxSelected>>',cmd_select_unit)
cmd_product_combo.place(x=150,y=220,width=200)
cmd_product_combo['state'] = 'disabled'
#-------- WIDGETS de création de commande
#--- COMBO: Sélection d'unité (nombre) produit commandé 
cmd_unit_label=tk.Label(tab1,font=('times new roman',12), anchor='w')
cmd_unit_label.place(x=0,y=250, width=150)
cmd_unit_combo=ttk.Combobox(tab1,font=('times new roman',12))
cmd_unit_combo.place(x=150,y=250,width=200)
cmd_unit_combo.bind('<<ComboboxSelected>>',cmd_button_submit)
cmd_unit_combo['state'] = 'disabled'
#-------- WIDGETS de création de commande
#--- BOUTON: Ajout du produit à la commande
cmd_submit=tk.Button(tab1,font=('times new roman',12), bg='blueviolet', \
                     fg='white', border = 2, command=cmd_submiter)
cmd_submit.place(x=260,y=280,width=90)
cmd_submit['state'] = 'disabled'
cmd_reset=tk.Button(tab1,text='Actualiser', font=('times new roman',12), \
                    bg = 'white', border = 2, command=cmd_reset_product)
cmd_reset.place(x=150,y=280,width=90)
cmd_msg=tk.Label(tab1, font=('times new roman',11), bg='black', fg='white')
cmd_msg.place(x=10, y=320, width=343, height=60)
#-------- WIDGETS de création de commande
#--- TABLEAU: Lister les commandes ajoutées
cmd_cap = tk.Label(tab1,font=('times new roman',12), bg='black', fg='white')
cmd_cap.place(x=360, y=100, width=340)
cmd_tab = ttk.Treeview(tab1, columns = (1,2,3,4), height=7, show = "headings" )
cmd_tab.place(x=360, y=130, width=340, height=220)
cmd_tab.heading(1, text = "QUANTITÉ")
cmd_tab.heading(2, text = "CATÉGORIE")
cmd_tab.heading(3, text = "PRODUIT")
cmd_tab.heading(4, text = "MONTANT")
cmd_tab.column(1, width = 65)
cmd_tab.column(2, width = 100)
cmd_tab.column(3, width = 100)
cmd_tab.column(4, width = 65)
#-------- WIDGETS de création de commande
#--- BOUTON: Ajout de à la commande
cmd_register = tk.Button(tab1, font=('times new roman',12), bg='blueviolet', \
                         fg='white', border = 2, command=cmd_registered)
cmd_register.place(x=360, y=350, width=170)
cmd_register['state'] = 'disabled'
#-------- WIDGETS de création de commande
#--- BOUTON: Suppression de à la commande
cmd_cancel = tk.Button(tab1, bg='red',fg='white', font=('times new roman',12), \
                       command=cmd_tab_erase)
cmd_cancel.place(x=530, y=350, width=170)
cmd_cancel['state'] = 'disabled'
  
#------------------------------------------------------------------------------------------
#--------------------------     WIDGETS DE LA ZONE D'AJOUT DE NOUVEAU PRODUIT
#--------------------------    ET TABLEAU D'AFFICHAGE DES PRODUITS
#------------------------------------------------------------------------------------------
#---- WIDGETS d'ajout de nouveau/existant produit
#- Variables d'éditions de produits
pr_var = {
    'range':'',
    'product':'',
    'unit':'',
    'cost':''
    }
pr_cs = ''
pr_pr = ''
pr_rg = ''
pr_ct = ''
#---- WIDGETS d'ajout de nouveau/existant produit
#-- Label: Entête
pr_head = tk.Label(tab2, text='Ajouter/Mettre à jour un produit', \
                   font=('times new roman', 24),bd='9',bg='white', width=1000).pack()
#---- WIDGETS d'ajout de nouveau/existant produit
#-- BOUTON: Choix nouveau/existant produit
pr_add_choice1=tk.Button(tab2,text='Nouveau Produit',font=('times new roman',9), \
                         bg='blueviolet', fg = 'white',command=pr_add_product)
pr_add_choice1.place(x=150,y=80,width=155)
pr_add_choice2=tk.Button(tab2,text='Mise à jour de Produit',font=('times new roman',9), \
                         bg='blueviolet', fg = 'white',command=pr_new_product)
pr_add_choice2.place(x=315,y=80,width=155)
#---- WIDGETS d'ajout de nouveau/existant produit
#-- CHAMP DE SAISIE: Nom de nouveau Produit
pr_product_label = tk.Label(tab2, font=('times new roman',12), anchor='w')
pr_product_label.place(x=0,y=110, width=150)
pr_product_label['text'] = ''
pr_product_entry=tk.Entry(tab2,font=('times new roman',12))
pr_product_entry.place(x=150,y=110,width=155)
pr_product_entry.bind('<Return>', pr_select_range)
pr_product_entry['state'] = 'disabled'
#---- WIDGETS d'ajout de nouveau/existant produit
#-- COMBO: Sélectionner un produit existant
pr_product_combo = ttk.Combobox(tab2,font=('times new roman',12))
pr_product_combo.place(x=315,y=110,width=155)
pr_product_combo['state'] = 'disabled'
pr_product_combo.bind('<<ComboboxSelected>>',pr_select_range)
pr_product_combo.bind('<Enter>', pr_list_products)
#---- WIDGETS d'ajout de nouveau/existant produit
#-- COMBO: Sélectionner une catégorie de produit
pr_range_label=tk.Label(tab2,font=('times new roman',12), anchor='w')
pr_range_label.place(x=0,y=140, width=150)
pr_range_label['text']=''
pr_range_combo=ttk.Combobox(tab2,font=('times new roman',12))
pr_range_combo.bind('<<ComboboxSelected>>',pr_select_unit)
pr_range_combo.place(x=150,y=140,width=320)
pr_range_combo['state'] = 'disabled'
#---- WIDGETS d'ajout de nouveau/existant produit
#-- COMBO: Sélectionner le nombre du produit à stocker
pr_unit_label=tk.Label(tab2,font=('times new roman',12), anchor='w')
pr_unit_label.place(x=0,y=170, width=150)
pr_unit_label['text'] = ''
pr_unit_combo=ttk.Combobox(tab2,font=('times new roman',12))
pr_unit_combo.place(x=150,y=170,width=320)
pr_unit_combo['state'] = 'disabled'
#---- WIDGETS d'ajout de nouveau/existant produit
#-- CHAMP DE SAISIE: Saisir le coup de l'unité du produit
pr_cost_label=tk.Label(tab2,font=('times new roman',12), anchor='w')
pr_cost_label.place(x=0,y=200, width=150)
pr_cost_label['text'] = ''
pr_cost_entry=tk.Entry(tab2,font=('times new roman',12))
pr_cost_entry.place(x=150,y=200,width=320)
pr_cost_entry['state'] = 'disabled'
#---- WIDGETS d'ajout de nouveau/existant produit
#-- BOUTONS: Soumission / Annulation
pr_submit=tk.Button(tab2, text='Enregistrer',state='disabled',font=('times new roman',15), \
                    bg='blueviolet',fg='white', border = 3,command = pr_submit_product)
pr_submit.place(x=315,y=230,width=155)
pr_cancel=tk.Button(tab2, text='Actualiser',font=('times new roman',15), bg='white', \
                    border = 3,command = pr_reset_product)
pr_cancel.place(x=150,y=230,width=155)
pr_submit['state'] = 'disabled'
#---- WIDGETS d'ajout de nouveau/existant produit
#-- Label: Zone de notification
pr_msg=tk.Label(tab2, font=('times new roman', 12), bg='black', fg='white')
pr_msg.place(x=0, y=280, width=700, height = 100)

#------------------------------------------------------------------------------------------
#--------------------------     WIDGETS DE LA ZONE D'AJOUT ET 
# -------------------------     DE MODIFICATION DE CATÉGORIE DE PRODUIT
#------------------------------------------------------------------------------------------
#-- WIDGETS de création et édition de catégories 
#-- ENTËTE
head2 = tk.Label(tab3, text='Ajouter une nouvelle catégorie', font=('times new roman', 24), \
                 bg='white',relief=GROOVE).place(x=0,y=0,width=700)
#-- WIDGETS de création et édition de catégories 
#-----------AJOUTER UNE CATÉGORIE
range_label = tk.Label(tab3, text='Nom de la catégorie', font=('times new roman',12), anchor='w')
range_label.place(x=50,y=60)
range_entry=tk.Entry(tab3,font=('times new roman',12))
range_entry.place(x=200,y=60,width=230)
range_submit = tk.Button(tab3, text='Enregistrer',font=('times new roman',10), \
                         bg='blueviolet',fg='white', command=add_range)
range_submit.place(x=450,y=60)
add_msg=tk.Label(tab3, font=('times new roman',12), bg='black', fg='white')
add_msg.place(x=0, y=100, width=700, height = 50)
#-- WIDGETS de création et édition de catégories 
#-----------CHOISIR UNE CATÉGORIE À SUPPRIMER OU SUPPRIMER
head3 = tk.Label(tab3, text='Modifier / Supprimer une catégorie de produit', font=('times new roman', 24), \
                 bg='white',relief=GROOVE).place(x=0,y=150,width=700)
range_label2 = tk.Label(tab3, text='Choisir une catégorie', font=('times new roman',12), anchor='w')
range_label2.place(x=50,y=250)
range_combo2 = ttk.Combobox(tab3,font=('times new roman',12))
range_combo2.place(x=200,y=250,width=210)
range_combo2.bind('<Enter>', list_ranges)
range_combo2['state'] = 'readonly'
#-- WIDGETS de création et édition de catégories 
#-----------BOUTON POUR: SUPPRIMER / SUPPRIMER / CONFIRMER / ANNULER
range_modify2 = tk.Button(tab3, text='Modifier',font=('times new roman',10), bg='yellow', \
                          command=ask_modify_range)
range_modify2.place(x=450,y=250, width=70)
range_del2 = tk.Button(tab3, text='Supprimer',font=('times new roman',10), bg='red',fg='white', \
                       command=ask_delete_range)
range_del2.place(x=550,y=250, width=70)

modify_lab=tk.Label(tab3)
modify_lab.place(x=50, y=300)
modify_en=tk.Entry(tab3,font=('times new roman',12))
modify_en.place(x=200, y=300, width=210)
modify_en['state']='disabled'
range_mod_conf = tk.Button(tab3,font=('times new roman',10), bg='blueviolet',fg='white', \
                           command=modify_range)
range_mod_conf.place(x=450,y=300, width=70)
range_no_conf = tk.Button(tab3,font=('times new roman',10), bg='white', command=no_modify_range)
range_no_conf.place(x=550,y=300, width=70)
range_mod_conf['command']=''
range_no_conf['command']=''
modify_msg=tk.Label(tab3,font=('times new roman',10), bg='black', fg='white')
modify_msg.place(x=0, y=330, width=700, height = 50)

#-----------------------------------------------------------------------------------
#---------------------------------CONTENEUR DROITE----------------------------------
#-----------------------------------------------------------------------------------
lab_right = tk.Label(root, bg="black")
lab_right.place(x=705,y=90, width = 500,height = 525)

#--------------------------------------------------------------------------------------
#-------------------------------BOUTONS POUR LISTER LES CLIENTS / PRODUITS / COMMANDES
#-------------------------------------------------------------------------------------
customers_head = tk.Button(root, text="Liste des clients (F5)", font = ("Times new roman", 11), \
                          border=3,bg='blueviolet',fg='white',command=customers_display)
customers_head.place(x=705, y=65, width = 175)
products_head = tk.Button(root, text="Liste des produits (F6)", font = ("Times new roman", 11), \
                           border=3,bg='blueviolet',fg='white', command=products_display)
products_head.place(x=880, y=65, width = 155)
orders_head = tk.Button(root, text="Liste des commandes (F7)", font = ("Times new roman", 11), \
                        border=3,bg='blueviolet',fg='white',command=orders_display)
orders_head.place(x=1035, y=65, width = 165)

#------------------------------------------------------------------------------------------------
#---------------------------------- BARE DE RECHERCHE
#------------------------------------------------------------------------------------------------
search_label = tk.Label(root, font = ("Times new roman" ,  11), bg="white", fg="black")
search_label.place(x=706,y=95, width = 160,height = 25)
search_combo = ttk.Combobox(root)
search_combo.place(x=865, y=95, width = 85, height = 25)
search_entry = tk.Entry(root, font = ("Arial" ,  10))
search_entry.place(x=950, y=95, width = 355, height = 25)
search_label['state'] = 'disabled'
search_combo['state'] = 'disabled'
search_entry['state'] = 'disabled'

#------------------------------------------------------------------------------------------------------------
#-------------------------------------  CRÉATION DU TABLEAU D'AFFICHAGE DES CLIENTS / PRODUITS / COMMANDES
#-----------------------------------------------------------------------------------------------------------
table = ttk.Treeview(root, columns = (1,2,3,4,5,6), height = 6, show = "headings" )
table.place(x = 705, y = 120, width = 500, height = 370)

#------------------------------------------------------------------------------------------------------------
#-------------------------------------  CRÉATION DE LA ZONE D'AFFICHAGE DES DÉTAILS 
#-------------------------------------  DES CLIENTS / PRODUITS / COMMANDES
#-----------------------------------------------------------------------------------------------------------
#------Message par défaut
details_label = tk.Label(root, text="Sélectionnez un produit, un client ou une commande \n pour afficher les détails", \
                         bg="black", fg="white", border=2)
details_label.place(x = 705, y = 490, width=500, height=105)
#------Déclaration de widgets d'affichage
lblImage = Label(root, bd=5,relief=GROOVE)
lab1 = tk.Label(root, bg="black", fg="white")
lab2 = tk.Label(root, bg="black", fg="white")
lab3 = tk.Label(root,bg="black", fg="white")
lab4 = tk.Label(root,bg="black", fg="white", anchor='w')
lab5 = tk.Label(root,bg="black", fg="white", anchor='w')
btn_update_button = Button(root,bg="yellow")
btn_delete_button = Button(root,bg="red")

#--Bouton ou image selon l'etat de la commande (en cours ou réglée)
btn_deliver =Button(root, font=('times new roman', 10,'bold'))
lbl_deliver =Label(root)

#------------------------------------------------------------------------------------------------------------
#-------------------------------------AFFICHAGE DES INSIGHTS
#-----------------------------------------------------------------------------------------------------------
insight_cover = tk.Label(root, text="",bg="black", fg="white", border=2)
insight_cover.place(x =0, y = 490, width = 700,height = 105)
insight_header = tk.Label (root, text= "Insights de ce mois ci ",bd=9,relief=GROOVE, \
                           font=("times new roman",16,"bold"),bg="white",fg="green")
insight_header.place(x=0, y=480,width=700)
#------------INSIGHTS: TOTAL DE CATÉGORIES
insight_ranges_label = tk.Label(root, text = "Total Catégories :  ",bg="black", fg="white",anchor='w')
insight_ranges_label.place(x=0, y=530)
insight_ranges_info = tk.Label(root, font = ('Arial', 14,'bold'),bg="black", fg="white",anchor='e')
insight_ranges_info.place(x=85, y=525,width=60)
#------------INSIGHTS: TOTAL DE PRODUITS
insight_products_label =tk.Label(root, text = "Total Produits :  ",bg="black", fg="white",anchor='w')
insight_products_label.place(x=0, y=550)
insight_products_info = tk.Label(root, font = ('Arial', 14,'bold'),bg="black", fg="white",anchor='e')
insight_products_info.place(x=85, y=545,width=60)
#------------INSIGHTS: TOTAL DE CLIENTS
insight_customers_label =tk.Label(root, text = "Total Clients :  ",bg="black", fg="white",anchor='w')
insight_customers_label.place(x=0, y=570)
insight_customers_info = tk.Label(root, font = ('Arial', 14,'bold'),bg="black", fg="white",anchor='e')
insight_customers_info.place(x=85, y=565,width=60)
#------------INSIGHTS: COMMANDES EN COURS (CE MOIS_CI)
insight_new_order =tk.Label(root, text = "Commande(s) en cours    :  ",bg="black", fg="white",anchor='w')
insight_new_order.place(x=150, y=530)
insight_new_order_info=tk.Label(root,anchor='e', font = ('Arial', 13,'bold'), fg='yellow',bg="black")
insight_new_order_info.place(x=350, y=527,width=130)
#------------INSIGHTS: VENDU (CE MOIS_CI)
insight_new_products =tk.Label(root, text = "Produits Vendus (Nombre/Coût) :  ",bg="black", fg="white",anchor='w')
insight_new_products.place(x=150, y=550)
insight_new_products_info = tk.Label(root,bg="black", font = ('Arial', 13,'bold'),fg='green',anchor='e')
insight_new_products_info.place(x=350,y=547,width=130)
#------------INSIGHTS: NOUVEAU(X) CLIENT(S) (CE MOIS_CI)
insight_new_customers =tk.Label(root, text = "Nouveau(x) client(s) obtenu / Total :  ",bg="black", fg="white",anchor='w')
insight_new_customers.place(x=150, y=570)
insight_new_customers_info = tk.Label(root,bg="black", fg="grey",anchor='e', font = ('Arial', 13,'bold'))
insight_new_customers_info.place(x=350,y=567,width=130)
#------------INSIGHTS: MEILLEUR PRODUIT (CE MOIS_CI)
background_best = tk.Label(root, bg="White", bd=9, relief=GROOVE)
background_best.place(x=490, y=512, width=210, height=85 )
insight_best = tk.Label(root, text = "Meilleur produit",font = ('times new roman', 14),bg="black", fg="white")
insight_best.place(x=493, y=515,width=200)
best_classification_show = tk.Button(root, image = stat_ico, bg="white", fg="black", command = best_product_classification_details)
best_classification_show.place(x=665, y=515)
# Création du label
insight_best_info = tk.Label(root, bg="black", fg='blue', font=('Arial', 14, 'bold'))
insight_best_info.place(x=493, y=542, width=200)
# Lance la fonction pour faire clignoter le texte
toggle_best_product_color(insight_best_info, 'green', 'yellow', 'red', 'blue')  # Vous pouvez ajuster les couleurs ici
insight_best_info2 =tk.Label(root, bg="black", fg='white', font = ('Arial', 10,'italic'))
insight_best_info2.place(x=493,y=570,width=200)
#------INSIGHTS: ACTUALISATION  (chaque 10 millisecondess)
insights_actualisation() 
#----- SUPPRESSION DES DONNÉES INUTILISÉES (chaque 100 millisecondess)
clean_unused_data()
#----- Vérification et copie des papiers d'impression
verify_print_paper()

#-------------------------------------------------------------------------------------------------
#-------- RACCOURCIS CLAVIER 
#-------------------------------------------------------------------------------------------------
# Définition des fonctions à appeler pour les raccourcis clavier
# Dictionnaire de raccourcis et des fonctions associées
hotkeys = {
    '<esc>': close_all_toplevels,
    '<f1>': open_tab0,
    '<f2>': open_tab1,
    '<f3>': open_tab2,
    '<f4>': open_tab3,
    '<f5>': customers_display,
    '<f6>': products_display,
    '<f7>': orders_display,
    '<f8>': best_product_classification_details,
}

# Fonction pour démarrer l'écoute des touches
def start_hotkeys_listener():
    with keyboard.GlobalHotKeys(hotkeys) as listener:
        listener.join()

# Démarrer l'écouteur dans un thread séparé pour ne pas bloquer l'application
hotkey_thread = threading.Thread(target=start_hotkeys_listener)
hotkey_thread.start()

#-------------------------------------------------------------------------------------------------
#--------FORMULAIRE DE CONNEXION
#-------------------------------------------------------------------------------------------------
connexion_label=tk.Label(root,image = cover,font=("Roboto" ,  18))
connexion_label.place(x=0,y=45, width=1200,height=570)
connexion_entry=tk.Entry(root,show='●', font=("Roboto" ,  15) )
connexion_entry.bind('<Return>', login)
connexion_entry.place(x=450,y=370, width=245)
connexion_entry.bind('<Enter>', signup_please)
#-----------AFICHER CACHER MOT DE PASSE
hidden = True
btn_hv=tk.Button(root,image=view,width=30,height=20,font='Times 15 bold',bg='white',command=s_h_entry)
btn_hv.place(x=660,y=371)
#-----------BOUTON ENTRER
btn_enter=tk.Button(root, text="Entrer",font='Times 8 bold',bg='blue', fg="white",command=login)
btn_enter.place(x=695,y=371)
#---------Label de dialogue de connexion
connexion_msg = tk.Label(root, text = 'Entrer votre mot de passe ',font=('Times new roman', 15))
connexion_msg.place(x=450,y=420, width=300,height=50)
connexion_msg.bind('<Enter>', signup_please)

#================================================================================
# Création d'un label avec le texte du droit d'auteur du développeur
#================================================================================
# copyright_label = tk.Label(root, text=f"Copyright: {developer['name']} - {month_names[mymouth]} {myyear} - Tous droits réservés.", width=1200, height=5, bg='lightgray')
# copyright_label.pack(side=tk.BOTTOM, pady=(0, 600))
# copyright_label.place(x=0, y=root.winfo_height() - 5)
#================================================================================
#------------------------------------  AFFICHAGE EN BOUCLE DE L'INTERFACE
#================================================================================
root.mainloop() 
