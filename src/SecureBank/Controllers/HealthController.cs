using Microsoft.AspNetCore.Mvc;

namespace SecureBank.Controllers;

[ApiController]
[Route("api/[controller]")]
public class HealthController : ControllerBase
{
    [HttpGet]
    public IActionResult GetHealth()
    {
        return Ok(new { status = "healthy", version = "1.0.0" });
    }
}
