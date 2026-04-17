// ============================================================
// CORRECTION : Endpoint debug securise
// En production, aucun secret n'est expose.
// ============================================================

using Microsoft.AspNetCore.Mvc;

namespace SecureBank.Controllers;

[ApiController]
[Route("api/[controller]")]
public class DebugController : ControllerBase
{
    [HttpGet]
    public IActionResult GetDebugInfo()
    {
        var env = Environment.GetEnvironmentVariable("ASPNETCORE_ENVIRONMENT") ?? "Production";

        if (env == "Production")
            return StatusCode(403, new { error = "Endpoint desactive en production" });

        // Meme en dev, ne jamais exposer de secrets
        return Ok(new
        {
            app_version = "2.0.0",
            environment = env,
            database_configured = !string.IsNullOrEmpty(Environment.GetEnvironmentVariable("DATABASE_PATH")),
            dotnet_version = Environment.Version.ToString()
        });
    }
}
