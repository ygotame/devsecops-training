# Atelier DevSecOps - Securite Applicative (AppSec) - C# / Azure DevOps

## SecureBank API - Securisez une application et son pipeline CI/CD

### Contexte

Vous venez d'integrer l'equipe SecureBank en tant qu'ingenieur DevSecOps. L'application ASP.NET Core a ete developpee rapidement pour un MVP et comporte plusieurs vulnerabilites critiques. Votre mission : identifier et corriger ces failles, puis mettre en place un pipeline Azure DevOps securise.

### Duree

1h a 1h30

### Prerequis

- .NET 8 SDK
- Docker
- Git
- Visual Studio 2022 ou VS Code (avec extension C#)
- Compte Azure DevOps (pour le pipeline CI/CD)

### Demarrage rapide

```bash
# Cloner le repository
git clone <url-du-repo>
cd devsecops-training

# Restaurer et lancer
dotnet restore src/SecureBank/SecureBank.csproj
dotnet run --project src/SecureBank/SecureBank.csproj
```

L'API est accessible sur `http://localhost:5000`

### Endpoints disponibles

| Methode | Endpoint              | Description                    |
|---------|-----------------------|--------------------------------|
| GET     | `/api/health`         | Health check                   |
| GET     | `/api/users`          | Liste des utilisateurs         |
| GET     | `/api/users/search`   | Recherche par nom              |
| POST    | `/api/users`          | Creation d'utilisateur         |
| POST    | `/api/config`         | Mise a jour config (YAML)      |
| POST    | `/api/transactions`   | Enregistrer une transaction    |
| GET     | `/api/debug`          | Informations de debug          |

### Arborescence

```
devsecops-training/
├── src/SecureBank/
│   ├── Controllers/
│   │   ├── UsersController.cs       # Injection SQL
│   │   ├── ConfigController.cs      # Deserialisation YAML
│   │   ├── DebugController.cs       # Secrets exposes
│   │   ├── HealthController.cs
│   │   └── TransactionsController.cs
│   ├── Models/User.cs
│   ├── Data/DatabaseHelper.cs
│   ├── Program.cs
│   └── SecureBank.csproj            # Dependances (a examiner)
├── pipelines/
│   └── azure-pipelines.yml          # Pipeline initial
├── docs/
│   └── WORKSHOP.md                  # Consignes de l'atelier
├── .env                             # Configuration (a examiner)
├── .env.example
├── .gitignore                       # (a examiner)
├── .gitleaks.toml
└── Dockerfile                       # (a examiner)
```

### Consignes

Consultez le fichier [docs/WORKSHOP.md](docs/WORKSHOP.md) pour les instructions detaillees.

### Licence

Usage pedagogique uniquement. Les vulnerabilites sont intentionnelles.
