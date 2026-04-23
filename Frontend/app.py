import tkinter as tk
from tkinter import messagebox, simpledialog
import requests

API = "http://127.0.0.1:8000"

def ajouter():
    try:
        user = {
            "name": nom.get(),
            "age": int(age.get()),
            "city": ville.get()
        }
        r = requests.post(f"{API}/users", json=user)
        if r.status_code == 200:
            nom.delete(0, tk.END)
            age.delete(0, tk.END)
            ville.delete(0, tk.END)
            afficher()
            messagebox.showinfo("Succès", "Utilisateur ajouté")
        else:
            messagebox.showerror("Erreur", "Impossible d'ajouter l'utilisateur")
    except:
        messagebox.showerror("Erreur", "Vérifie les champs")

def afficher():
    liste.delete(0, tk.END)
    try:
        users = requests.get(f"{API}/users").json()
        for u in users:
            liste.insert(tk.END, f"{u['id']} | {u['name']} | {u['age']} | {u['city']}")
    except:
        messagebox.showerror("Erreur", "Le backend n'est pas lancé")

def supprimer():
    selection = liste.curselection()
    if not selection:
        messagebox.showwarning("Erreur", "Sélectionne un utilisateur")
        return

    ligne = liste.get(selection[0])
    user_id = ligne.split(" | ")[0]
    requests.delete(f"{API}/users/{user_id}")
    afficher()
    messagebox.showinfo("Succès", "Utilisateur supprimé")

def modifier():
    selection = liste.curselection()
    if not selection:
        messagebox.showwarning("Erreur", "Sélectionne un utilisateur")
        return

    ligne = liste.get(selection[0]).split(" | ")
    user_id = ligne[0]

    new_name = simpledialog.askstring("Modifier", "Nouveau nom :", initialvalue=ligne[1])
    new_age = simpledialog.askstring("Modifier", "Nouvel âge :", initialvalue=ligne[2])
    new_city = simpledialog.askstring("Modifier", "Nouvelle ville :", initialvalue=ligne[3])

    if not new_name or not new_age or not new_city:
        return

    user = {
        "name": new_name,
        "age": int(new_age),
        "city": new_city
    }

    requests.put(f"{API}/users/{user_id}", json=user)
    afficher()
    messagebox.showinfo("Succès", "Utilisateur modifié")

def ajouter_amitie():
    user1 = id_friend_1.get()
    user2 = id_friend_2.get()

    if not user1 or not user2:
        messagebox.showwarning("Erreur", "Entre les 2 IDs")
        return

    r = requests.post(f"{API}/friends/{user1}/{user2}")
    if r.status_code == 200:
        messagebox.showinfo("Succès", "Amitié ajoutée")
        id_friend_1.delete(0, tk.END)
        id_friend_2.delete(0, tk.END)
    else:
        messagebox.showerror("Erreur", "Impossible d'ajouter l'amitié")

def voir_amis():
    liste_resultats.delete(0, tk.END)
    user_id = id_user_relation.get()

    if not user_id:
        messagebox.showwarning("Erreur", "Entre un ID utilisateur")
        return

    r = requests.get(f"{API}/friends/{user_id}")
    if r.status_code == 200:
        amis = r.json()
        for a in amis:
            liste_resultats.insert(tk.END, f"AMI | {a['id']} | {a['name']} | {a['age']} | {a['city']}")
    else:
        messagebox.showerror("Erreur", "Impossible d'afficher les amis")

def ajouter_abonnement():
    user1 = id_follow_1.get()
    user2 = id_follow_2.get()

    if not user1 or not user2:
        messagebox.showwarning("Erreur", "Entre les 2 IDs")
        return

    r = requests.post(f"{API}/follows/{user1}/{user2}")
    if r.status_code == 200:
        messagebox.showinfo("Succès", "Abonnement ajouté")
        id_follow_1.delete(0, tk.END)
        id_follow_2.delete(0, tk.END)
    else:
        messagebox.showerror("Erreur", "Impossible d'ajouter l'abonnement")

def voir_abonnements():
    liste_resultats.delete(0, tk.END)
    user_id = id_user_relation.get()

    if not user_id:
        messagebox.showwarning("Erreur", "Entre un ID utilisateur")
        return

    r = requests.get(f"{API}/follows/{user_id}")
    if r.status_code == 200:
        follows = r.json()
        for f in follows:
            liste_resultats.insert(tk.END, f"SUIT | {f['id']} | {f['name']} | {f['age']} | {f['city']}")
    else:
        messagebox.showerror("Erreur", "Impossible d'afficher les abonnements")

def voir_plus_connectes():
    liste_resultats.delete(0, tk.END)
    r = requests.get(f"{API}/most-connected")
    if r.status_code == 200:
        results = r.json()
        for item in results:
            liste_resultats.insert(tk.END, f"{item['name']} | {item['relations']} relations")
    else:
        messagebox.showerror("Erreur", "Impossible d'afficher l'analyse")

def voir_suggestions():
    liste_resultats.delete(0, tk.END)
    user_id = id_user_relation.get()

    if not user_id:
        messagebox.showwarning("Erreur", "Entre un ID utilisateur")
        return

    r = requests.get(f"{API}/suggestions/{user_id}")
    if r.status_code == 200:
        suggestions = r.json()
        for s in suggestions:
            liste_resultats.insert(tk.END, f"SUGGESTION | {s['id']} | {s['name']} | {s['age']} | {s['city']}")
    else:
        messagebox.showerror("Erreur", "Impossible d'afficher les suggestions")

fenetre = tk.Tk()
fenetre.title("Réseau social - Neo4j")
fenetre.geometry("900x800")

tk.Label(fenetre, text="Ajouter un utilisateur").pack()
tk.Label(fenetre, text="Nom").pack()
nom = tk.Entry(fenetre, width=40)
nom.pack()

tk.Label(fenetre, text="Age").pack()
age = tk.Entry(fenetre, width=40)
age.pack()

tk.Label(fenetre, text="Ville").pack()
ville = tk.Entry(fenetre, width=40)
ville.pack()

tk.Button(fenetre, text="Ajouter utilisateur", command=ajouter).pack(pady=5)
tk.Button(fenetre, text="Afficher utilisateurs", command=afficher).pack(pady=5)
tk.Button(fenetre, text="Modifier utilisateur", command=modifier).pack(pady=5)
tk.Button(fenetre, text="Supprimer utilisateur", command=supprimer).pack(pady=5)

tk.Label(fenetre, text="Liste des utilisateurs").pack()
liste = tk.Listbox(fenetre, width=110, height=12)
liste.pack(pady=10)

tk.Label(fenetre, text="Créer une amitié").pack()
tk.Label(fenetre, text="ID utilisateur 1").pack()
id_friend_1 = tk.Entry(fenetre, width=40)
id_friend_1.pack()

tk.Label(fenetre, text="ID utilisateur 2").pack()
id_friend_2 = tk.Entry(fenetre, width=40)
id_friend_2.pack()

tk.Button(fenetre, text="Ajouter amitié", command=ajouter_amitie).pack(pady=5)

tk.Label(fenetre, text="Créer un abonnement").pack()
tk.Label(fenetre, text="ID utilisateur 1").pack()
id_follow_1 = tk.Entry(fenetre, width=40)
id_follow_1.pack()

tk.Label(fenetre, text="ID utilisateur 2").pack()
id_follow_2 = tk.Entry(fenetre, width=40)
id_follow_2.pack()

tk.Button(fenetre, text="Ajouter abonnement", command=ajouter_abonnement).pack(pady=5)

tk.Label(fenetre, text="ID utilisateur pour les relations / suggestions").pack()
id_user_relation = tk.Entry(fenetre, width=40)
id_user_relation.pack()

tk.Button(fenetre, text="Voir amis", command=voir_amis).pack(pady=5)
tk.Button(fenetre, text="Voir abonnements", command=voir_abonnements).pack(pady=5)
tk.Button(fenetre, text="Voir suggestions d'amis", command=voir_suggestions).pack(pady=5)
tk.Button(fenetre, text="Voir les plus connectés", command=voir_plus_connectes).pack(pady=5)

tk.Label(fenetre, text="Résultats").pack()
liste_resultats = tk.Listbox(fenetre, width=110, height=15)
liste_resultats.pack(pady=10)

afficher()
fenetre.mainloop()