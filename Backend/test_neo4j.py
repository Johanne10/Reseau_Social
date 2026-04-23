from db import test_connection

try:
    test_connection()
    print("Connexion à Neo4j réussie !")
except Exception as e:
    print("Erreur de connexion :", e)