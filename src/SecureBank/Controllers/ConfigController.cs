using Microsoft.AspNetCore.Mvc;
using YamlDotNet.Serialization;
using YamlDotNet.Serialization.NamingConventions;

namespace SecureBank.Controllers;

[ApiController]
[Route("api/[controller]")]
public class ConfigController : ControllerBase
{
    // ============================================================
    // VULNERABILITE : Deserialisation YAML non securisee
    // La methode Deserialize<object> avec un Deserializer sans
    // restriction de types permet l'injection d'objets arbitraires.
    // En production, utiliser DeserializerBuilder avec des types
    // explicitement autorises.
    // ============================================================
    [HttpPost]
    public IActionResult UpdateConfig()
    {
        using var reader = new StreamReader(Request.Body);
        var rawYaml = reader.ReadToEndAsync().Result;

        try
        {
            // VULNERABLE : deserialisation sans restriction de types
            var deserializer = new DeserializerBuilder()
                .WithNamingConvention(UnderscoredNamingConvention.Instance)
                .IgnoreUnmatchedProperties()
                .Build();

            var config = deserializer.Deserialize<object>(rawYaml);
            return Ok(new { message = "Configuration mise a jour", config = config?.ToString() });
        }
        catch (Exception ex)
        {
            return BadRequest(new { error = $"YAML invalide: {ex.Message}" });
        }
    }
}
