import mysql.connector

# Connessione al database MySQL
def connect_db():
    return mysql.connector.connect(
        host="127.0.0.1",  # Modifica se necessario
        user="user",       # Il tuo utente MySQL
        password="password",   # La tua password MySQL
        database="space_invaders"
    )

def register_player(player_name):
    """
    Registra il giocatore inserendo il nome e un punteggio iniziale 0.
    Restituisce l'id del record inserito.
    """
    try:
        db = connect_db()
        cursor = db.cursor()
        query = "INSERT INTO scores (player_name, score) VALUES (%s, %s)"
        cursor.execute(query, (player_name, 0))
        db.commit()
        player_id = cursor.lastrowid   # Recupera l'id dell'ultimo record inserito
        cursor.close()
        db.close()
        print(f"Giocatore registrato: {player_name} (id: {player_id})")
        return player_id
    except mysql.connector.Error as err:
        print(f"Errore nella registrazione del giocatore: {err}")
        return None

def update_score(player_id, score):
    """
    Aggiorna il punteggio del giocatore identificato da player_id.
    """
    try:
        db = connect_db()
        cursor = db.cursor()
        query = "UPDATE scores SET score=%s WHERE id=%s"
        cursor.execute(query, (score, player_id))
        db.commit()
        cursor.close()
        db.close()
        print(f"Punteggio aggiornato: id {player_id} - {score}")
    except mysql.connector.Error as err:
        print(f"Errore nell'aggiornamento del punteggio: {err}")

# Esempio di test (puoi commentare questa parte quando la usi nei tuoi moduli)
if __name__ == "__main__":
    player_id = register_player("TestPlayer")
    update_score(player_id, 50)
