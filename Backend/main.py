from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from neo4j import GraphDatabase
from pydantic import BaseModel
from uuid import uuid4
import os
from dotenv import load_dotenv

load_dotenv()

URI = os.getenv("NEO4J_URI")
USER = os.getenv("NEO4J_USER")
PASSWORD = os.getenv("NEO4J_PASSWORD")

if not URI or not USER or not PASSWORD:
    raise ValueError("Variables d'environnement Neo4j manquantes.")

driver = GraphDatabase.driver(URI, auth=(USER, PASSWORD))

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("shutdown")
def shutdown_event():
    driver.close()

class User(BaseModel):
    name: str
    age: int
    city: str

@app.post("/users")
def create_user(user: User):
    user_id = str(uuid4())

    query = """
    CREATE (u:User {id: $id, name: $name, age: $age, city: $city})
    RETURN u
    """

    with driver.session() as session:
        session.run(query, id=user_id, name=user.name, age=user.age, city=user.city)

    return {"message": "Utilisateur ajouté", "id": user_id}

@app.get("/users")
def get_users():
    query = """
    MATCH (u:User)
    RETURN u
    ORDER BY u.name
    """

    users = []
    with driver.session() as session:
        result = session.run(query)
        for record in result:
            users.append(dict(record["u"]))

    return users

@app.put("/users/{user_id}")
def update_user(user_id: str, user: User):
    query = """
    MATCH (u:User {id: $id})
    SET u.name = $name, u.age = $age, u.city = $city
    RETURN u
    """

    with driver.session() as session:
        result = session.run(query, id=user_id, name=user.name, age=user.age, city=user.city)
        record = result.single()

    if not record:
        raise HTTPException(status_code=404, detail="Utilisateur introuvable")

    return {"message": "Utilisateur modifié"}

@app.delete("/users/{user_id}")
def delete_user(user_id: str):
    query = """
    MATCH (u:User {id: $id})
    DETACH DELETE u
    """

    with driver.session() as session:
        session.run(query, id=user_id)

    return {"message": "Utilisateur supprimé"}

@app.post("/friends/{user1_id}/{user2_id}")
def add_friend(user1_id: str, user2_id: str):
    query = """
    MATCH (a:User {id: $id1}), (b:User {id: $id2})
    CREATE (a)-[:FRIEND]->(b)
    RETURN a, b
    """

    with driver.session() as session:
        result = session.run(query, id1=user1_id, id2=user2_id)
        record = result.single()

    if not record:
        raise HTTPException(status_code=404, detail="Utilisateur introuvable")

    return {"message": "Relation d'amitié ajoutée"}

@app.get("/friends/{user_id}")
def get_friends(user_id: str):
    query = """
    MATCH (u:User {id: $id})-[:FRIEND]-(f:User)
    RETURN DISTINCT f
    ORDER BY f.name
    """

    friends = []
    with driver.session() as session:
        result = session.run(query, id=user_id)
        for record in result:
            friends.append(dict(record["f"]))

    return friends

@app.post("/follows/{user1_id}/{user2_id}")
def add_follow(user1_id: str, user2_id: str):
    query = """
    MATCH (a:User {id: $id1}), (b:User {id: $id2})
    CREATE (a)-[:FOLLOWS]->(b)
    RETURN a, b
    """

    with driver.session() as session:
        result = session.run(query, id1=user1_id, id2=user2_id)
        record = result.single()

    if not record:
        raise HTTPException(status_code=404, detail="Utilisateur introuvable")

    return {"message": "Abonnement ajouté"}

@app.get("/follows/{user_id}")
def get_follows(user_id: str):
    query = """
    MATCH (u:User {id: $id})-[:FOLLOWS]->(f:User)
    RETURN f
    ORDER BY f.name
    """

    follows = []
    with driver.session() as session:
        result = session.run(query, id=user_id)
        for record in result:
            follows.append(dict(record["f"]))

    return follows

@app.get("/most-connected")
def most_connected():
    query = """
    MATCH (u:User)
    OPTIONAL MATCH (u)-[r]-()
    RETURN u.name AS name, count(r) AS nb_relations
    ORDER BY nb_relations DESC, name
    """

    results = []
    with driver.session() as session:
        result = session.run(query)
        for record in result:
            results.append({
                "name": record["name"],
                "relations": record["nb_relations"]
            })

    return results

@app.get("/suggestions/{user_id}")
def suggestions(user_id: str):
    query = """
    MATCH (u:User {id: $id})-[:FRIEND]-(ami)-[:FRIEND]-(suggestion:User)
    WHERE suggestion.id <> u.id
      AND NOT (u)-[:FRIEND]-(suggestion)
    RETURN DISTINCT suggestion
    ORDER BY suggestion.name
    """

    suggestions_list = []
    with driver.session() as session:
        result = session.run(query, id=user_id)
        for record in result:
            suggestions_list.append(dict(record["suggestion"]))

    return suggestions_list