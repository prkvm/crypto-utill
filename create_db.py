import sqlite3
from datetime import datetime

db_name = "crypto_history.sqlite"


class DataBase:
    def __init__(self):
        self.conn = sqlite3.connect(db_name, check_same_thread=False)
        self.cursor = self.conn.cursor()

    def do(self, query):
        self.cursor.execute(query)
        self.conn.commit()

    def create(self):
        self.cursor.execute('PRAGMA foreign_key=on')
        self.do('''CREATE TABLE IF NOT EXISTS history(
                                                id INTEGER PRIMARY KEY,
                                                date VARCHAR,
                                                coin VARCHAR,
                                                price VARCHAR,
                                                note VARCHAR)''')
        self.do('''CREATE TABLE IF NOT EXISTS favourite_list(
                                                    id INTEGER PRIMARY KEY,
                                                    coin VARCHAR)''')

    def add_to_favourite_list(self, coin_name):
        self.cursor.execute('INSERT INTO favourite_list(coin) VALUES(?)', [coin_name])
        self.conn.commit()

    def add_info_to_history(self, coin_name, coin_price):
        now = datetime.now()
        date = now.strftime("%d/%m/%Y %H:%M:%S")
        self.cursor.execute('INSERT INTO history(date, coin, price, note) VALUES(?, ?, ?, ?)',
                            [date, coin_name, coin_price, "Поле для заметки"])
        self.conn.commit()

    def delete_from_favourite_list(self, coin_name):
        self.cursor.execute("DELETE FROM favourite_list WHERE coin = ?", [coin_name])
        self.conn.commit()

    def get_coins_from_bd(self):
        self.cursor.execute('''SELECT coin FROM favourite_list''')
        names_of_coins = self.cursor.fetchall()
        return names_of_coins

    def selectALL(self):
        return self.cursor.execute("SELECT * FROM history").fetchall()

    def saveChangedHistory(self, modified):
        for key in modified:
            self.cursor.execute(f"UPDATE history SET note='{modified.get(key)}' WHERE id ={key}")
        self.conn.commit()

    def findNoteByWord(self, word):
        return self.cursor.execute(f"SELECT * FROM history WHERE note LIKE '%{word}%'").fetchall()


if __name__ == "__main__":
    database = DataBase()
    database.create()
