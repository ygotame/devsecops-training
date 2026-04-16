# Atelier DevSecOps - Securite Applicative (AppSec)

## SecureBank API - Securisez une application et son pipeline CI/CD

### Contexte

Vous venez d'integrer l'equipe SecureBank en tant qu'ingenieur DevSecOps. L'application a ete developpee rapidement pour un MVP et comporte plusieurs vulnerabilites critiques. Votre mission : identifier et corriger ces failles, puis mettre en place un pipeline CI/CD securise.

### Duree

1h a 1h30

### Prerequis

- Python 3.10+
- Docker
- Git
- Un editeur de code (VS Code recommande)
- Compte GitHub (pour le pipeline CI/CD)

### Demarrage rapide

```bash
# Cloner le repository
git clone <url-du-repo>
cd devsecops-training

# Installer les dependances
pip install -r requirements.txt

# Lancer l'application
python app/main.py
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
├── app/
│   ├── __init__.py
│   └── main.py              # Application a securiser
├── docs/
│   └── WORKSHOP.md          # Consignes de l'atelier
├── .github/workflows/
│   └── ci.yml               # Pipeline CI/CD initial
├── .env                     # Configuration (a examiner)
├── .env.example             # Template de configuration
├── .gitignore               # Fichiers ignores (a examiner)
├── .gitleaks.toml           # Config Gitleaks
├── Dockerfile               # Dockerfile (a examiner)
└── requirements.txt         # Dependances Python
```

### Consignes

Consultez le fichier [docs/WORKSHOP.md](docs/WORKSHOP.md) pour les instructions detaillees de l'atelier.

### Licence

Usage pedagogique uniquement. Les vulnerabilites sont intentionnelles.
