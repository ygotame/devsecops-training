using Microsoft.AspNetCore.Mvc;

namespace SecureBank.Controllers;

[ApiController]
[Route("api/[controller]")]
public class DebugController : ControllerBase
{
    // ============================================================
    // VULNERABILITE : Exposition de secrets via endpoint
    // Retourne toutes les variables d'environnement incluant
    // les cles API, mots de passe et tokens.
    // ============================================================
    [HttpGet]
    public IActionResult GetDebugInfo()
    {
        var envVars = new Dictionary<string, string?>();
        foreach (System.Collections.DictionaryEntry entry in Environment.GetEnvironmentVariables())
        {
            envVars[entry.Key.ToString()!] = entry.Value?.ToString();
        }

        return Ok(new
        {
            app_version = "1.0.0",
            environment = Environment.GetEnvironmentVariable("ASPNETCORE_ENVIRONMENT") ?? "Production",
            api_secret_key = Environment.GetEnvironmentVariable("API_SECRET_KEY"),
            db_password = Environment.GetEnvironmentVariable("DB_PASSWORD"),
            admin_token = Environment.GetEnvironmentVariable("ADMIN_TOKEN"),
            connection_string = Environment.GetEnvironmentVariable("DATABASE_URL"),
            all_env_vars = envVars
        });
    }
}
