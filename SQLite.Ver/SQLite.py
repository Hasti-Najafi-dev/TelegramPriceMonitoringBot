import sqlite3


class Sqlite:
    
    def __init__(self):
        self._create_channelID_table()
        self._create_user_state_table()
        
    
    def _connection(self):
        return sqlite3.Connection('./SQLite.ver/bot.db')
    
    def _create_channelID_table(self):
        with self._connection() as connection:
            cursor = connection.cursor()
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS ChannelsData(
                    id INTEGER PRIMARY KEY,
                    userID INTEGER,
                    channelID TEXT,
                    status BOOLEAN
                )
                """
            )
            connection.commit()
            cursor.close()
    
    
    def _create_user_state_table(self):
        with self._connection() as connection:
            cursor = connection.cursor()
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS UserState(
                    userID INTEGER PRIMARY KEY,
                    state TEXT
                )
                """
            )
            connection.commit()
            cursor.close()
    
        
        
    def add_channel(self, userID, channelID):
        with self._connection() as connection:
            cursor = connection.cursor()

            cursor.execute(
                """
                SELECT userID , channelID
                FROM ChannelsData
                WHERE channelID = ?
                """,
                (channelID,)
            )

            result = cursor.fetchone()

            if result:
                cursor.close()
                return False, result[0]

            cursor.execute(
                """
                INSERT INTO ChannelsData (userID, channelID, status)
                VALUES (?, ?, ?)
                """,
                (userID, channelID, False)
            )

            connection.commit()
            cursor.close()

            return True
        
    def get_channels(self, userID):
        with self._connection() as connection:
            cursor = connection.cursor()
            cursor.execute(
                """
                SELECT channelID
                FROM ChannelsData
                WHERE userID = ?
                """,
                (userID,)
            )

            result = cursor.fetchall()
            
            cursor.close()
            
            return result
         
    def remove_channel(self, channelID):
        with self._connection() as connection:
            cursor = connection.cursor()

            cursor.execute(
                """
                DELETE FROM ChannelsData
                WHERE channelID = ?
                """,
                (channelID,)
            )

            connection.commit()
            cursor.close()
        
    def get_status(self, channelID):
        with self._connection() as connection:
            cursor = connection.cursor()

            cursor.execute(
                """
                SELECT status
                FROM ChannelsData
                WHERE channelID = ?
                """,
                (channelID,)
            )

            result = cursor.fetchone()

            if result:
                cursor.close()
                return result[0]
            
            cursor.close()

            return None
        
    def status_on(self, channelID):
        with self._connection() as connection:
            cursor = connection.cursor()

            cursor.execute(
                """
                UPDATE ChannelsData
                SET status = ?
                WHERE channelID = ?
                """,
                (True, channelID)
            )

            connection.commit()
            cursor.close()
        
    def status_off(self, channelID):
        with self._connection() as connection:
            cursor = connection.cursor()
            cursor.execute(
                """
                UPDATE ChannelsData
                SET status = ?
                WHERE channelID = ?
                """,
                (False, channelID)
            )

            connection.commit()
            cursor.close()
        
    def set_state(self, userID, state):
        with self._connection() as connection:
            cursor = connection.cursor()

            cursor.execute(
                """
                SELECT userID FROM UserState
                WHERE userID = ?
                """,
                (userID,)
            )

            user = cursor.fetchone()

            if user:
                cursor.execute(
                    """
                    UPDATE UserState
                    SET state = ?
                    WHERE userID = ?
                    """,
                    (state, userID)
                )

            else:
                cursor.execute(
                    """
                    INSERT INTO UserState (userID, state)
                    VALUES (?, ?)
                    """,
                    (userID, state)
                )

            connection.commit()
            cursor.close()
        
    def get_state(self, userID):
        with self._connection() as connection:
            cursor = connection.cursor()

            cursor.execute(
                """
                SELECT state
                FROM UserState
                WHERE userID = ?
                """,
                (userID,)
            )

            result = cursor.fetchone()

            if result:
                cursor.close()
                return result[0]
            
            cursor.close()

            return None
    
    
    def get_sendable_channels(self):
        with self._connection() as connection:
            cursor = connection.cursor()

            cursor.execute(
                """
                SELECT channelID
                FROM ChannelsData
                WHERE status = ?
                """,
                (True,)
            )

            result = cursor.fetchall()
            
            cursor.close()

            return result
        
    

        
        