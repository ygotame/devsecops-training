using Microsoft.Data.Sqlite;
using SecureBank.Data;

DotNetEnv.Env.Load();

var builder = WebApplication.CreateBuilder(args);

builder.Services.AddControllers();
builder.Services.AddEndpointsApiExplorer();

var app = builder.Build();

// Initialiser la base de donnees TEST
DatabaseHelper.InitializeDatabase();

app.MapControllers();

app.Run("http://0.0.0.0:5000");
