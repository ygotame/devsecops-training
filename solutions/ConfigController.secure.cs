// ============================================================
// CORRECTION : Deserialisation YAML securisee
// Utilise un typage strict avec une classe de configuration
// au lieu de deserialiser vers object.
// ============================================================

using Microsoft.AspNetCore.Mvc;
using YamlDotNet.Serialization;
using YamlDotNet.Serialization.NamingConventions;

namespace SecureBank.Controllers;

public class AppConfig
{
    public string AppName { get; set; } = string.Empty;
    public string Version { get; set; } = string.Empty;
    public string LogLevel { get; set; } = "Information";
}

[ApiController]
[Route("api/[controller]")]
public class ConfigController : ControllerBase
{
    [HttpPost]
    public async Task<IActionResult> UpdateConfig()
    {
        using var reader = new StreamReader(Request.Body);
        var rawYaml = await reader.ReadToEndAsync();

        try
        {
            // SECURISE : deserialisation vers un type explicite
            var deserializer = new DeserializerBuilder()
                .WithNamingConvention(UnderscoredNamingConvention.Instance)
                .IgnoreUnmatchedProperties()
                .Build();

            var config = deserializer.Deserialize<AppConfig>(rawYaml);
            return Ok(new { message = "Configuration mise a jour", config = config?.AppName });
        }
        catch (Exception ex)
        {
            return BadRequest(new { error = $"YAML invalide: {ex.Message}" });
        }
    }
}
