using Microsoft.Data.Sqlite;

namespace SecureBank.Data;

public static class DatabaseHelper
{
    private static readonly string ConnectionString =
        $"Data Source={Environment.GetEnvironmentVariable("DATABASE_PATH") ?? "securebank.db"}";

    public static SqliteConnection GetConnection()
    {
        var conn = new SqliteConnection(ConnectionString);
        conn.Open();
        return conn;
    }

    public static void InitializeDatabase()
    {
        using var conn = GetConnection();

        using var createUsers = conn.CreateCommand();
        createUsers.CommandText = @"
            CREATE TABLE IF NOT EXISTS Users (
                Id INTEGER PRIMARY KEY AUTOINCREMENT,
                Username TEXT UNIQUE NOT NULL,
                Email TEXT NOT NULL,
                Password TEXT NOT NULL,
                Balance REAL DEFAULT 0.0,
                Role TEXT DEFAULT 'user'
            )";
        createUsers.ExecuteNonQuery();

        using var createTransactions = conn.CreateCommand();
        createTransactions.CommandText = @"
            CREATE TABLE IF NOT EXISTS Transactions (
                Id INTEGER PRIMARY KEY AUTOINCREMENT,
                UserId INTEGER,
                Amount REAL,
                Description TEXT,
                CreatedAt TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (UserId) REFERENCES Users(Id)
            )";
        createTransactions.ExecuteNonQuery();

        // Donnees de demonstration
        try
        {
            using var insert = conn.CreateCommand();
            insert.CommandText = @"
                INSERT INTO Users (Username, Email, Password, Balance, Role) VALUES
                ('admin', 'admin@securebank.local', 'admin123!', 99999.99, 'admin'),
                ('alice', 'alice@example.com', 'password123', 1500.00, 'user'),
                ('bob', 'bob@example.com', 'bob2024!', 3200.50, 'user')";
            insert.ExecuteNonQuery();
        }
        catch (SqliteException)
        {
            // Donnees deja presentes
        }
    }
}
