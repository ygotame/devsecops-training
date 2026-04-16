using Microsoft.AspNetCore.Mvc;
using Microsoft.Data.Sqlite;
using SecureBank.Data;
using SecureBank.Models;

namespace SecureBank.Controllers;

[ApiController]
[Route("api/[controller]")]
public class UsersController : ControllerBase
{
    // ============================================================
    // VULNERABILITE : Injection SQL
    // La requete utilise la concatenation de chaines.
    // ============================================================
    [HttpGet("search")]
    public IActionResult SearchUser([FromQuery] string username)
    {
        using var conn = DatabaseHelper.GetConnection();
        using var cmd = conn.CreateCommand();

        // VULNERABLE : concatenation directe dans la requete SQL
        cmd.CommandText = "SELECT Id, Username, Email, Balance, Role FROM Users WHERE Username = '" + username + "'";

        var users = new List<object>();
        try
        {
            using var reader = cmd.ExecuteReader();
            while (reader.Read())
            {
                users.Add(new
                {
                    Id = reader.GetInt32(0),
                    Username = reader.GetString(1),
                    Email = reader.GetString(2),
                    Balance = reader.GetDecimal(3),
                    Role = reader.GetString(4)
                });
            }
            return Ok(new { users });
        }
        catch (Exception ex)
        {
            return StatusCode(500, new { error = ex.Message });
        }
    }

    [HttpGet]
    public IActionResult ListUsers()
    {
        using var conn = DatabaseHelper.GetConnection();
        using var cmd = conn.CreateCommand();
        cmd.CommandText = "SELECT Id, Username, Email, Balance, Role FROM Users";

        var users = new List<object>();
        using var reader = cmd.ExecuteReader();
        while (reader.Read())
        {
            users.Add(new
            {
                Id = reader.GetInt32(0),
                Username = reader.GetString(1),
                Email = reader.GetString(2),
                Balance = reader.GetDecimal(3),
                Role = reader.GetString(4)
            });
        }
        return Ok(new { users });
    }

    [HttpPost]
    public IActionResult CreateUser([FromBody] CreateUserRequest request)
    {
        if (string.IsNullOrEmpty(request.Username) || string.IsNullOrEmpty(request.Email) || string.IsNullOrEmpty(request.Password))
            return BadRequest(new { error = "Champs requis: username, email, password" });

        using var conn = DatabaseHelper.GetConnection();
        using var cmd = conn.CreateCommand();
        cmd.CommandText = "INSERT INTO Users (Username, Email, Password) VALUES (@u, @e, @p)";
        cmd.Parameters.AddWithValue("@u", request.Username);
        cmd.Parameters.AddWithValue("@e", request.Email);
        cmd.Parameters.AddWithValue("@p", request.Password);

        try
        {
            cmd.ExecuteNonQuery();
            return Created("", new { message = $"Utilisateur {request.Username} cree" });
        }
        catch (SqliteException)
        {
            return Conflict(new { error = "Nom d'utilisateur deja pris" });
        }
    }
}
