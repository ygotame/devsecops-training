using Microsoft.AspNetCore.Mvc;
using SecureBank.Data;
using SecureBank.Models;

namespace SecureBank.Controllers;

[ApiController]
[Route("api/[controller]")]
public class TransactionsController : ControllerBase
{
    [HttpPost]
    public IActionResult CreateTransaction([FromBody] CreateTransactionRequest request)
    {
        if (request.UserId <= 0 || request.Amount == 0)
            return BadRequest(new { error = "Champs requis: userId, amount" });

        using var conn = DatabaseHelper.GetConnection();
        using var cmd = conn.CreateCommand();
        cmd.CommandText = "INSERT INTO Transactions (UserId, Amount, Description) VALUES (@uid, @amt, @desc)";
        cmd.Parameters.AddWithValue("@uid", request.UserId);
        cmd.Parameters.AddWithValue("@amt", request.Amount);
        cmd.Parameters.AddWithValue("@desc", request.Description);
        cmd.ExecuteNonQuery();

        return Created("", new { message = "Transaction enregistree" });
    }
}
