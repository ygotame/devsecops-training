# Consignes Participants - Atelier DevSecOps AppSec (C# / Azure DevOps)

## Objectifs de l'atelier

A la fin de cet atelier, vous serez capables de :

1. **Identifier** les vulnerabilites courantes dans une application ASP.NET Core
2. **Corriger** les failles de securite dans le code, la configuration et les dependances
3. **Securiser** un Dockerfile pour la production
4. **Construire** un pipeline Azure DevOps integrant des controles de securite automatises
5. **Comprendre** le lien entre les vulnerabilites techniques et les exigences de conformite

---

## Contexte

Vous rejoignez l'equipe SecureBank. L'application a ete livree en urgence. Un audit de securite interne a revele des problemes critiques. Vous avez 1h30 pour securiser l'ensemble.

---

## Mode de travail

**Challenge semi-autonome** : vous travaillez en binome ou individuellement. Le formateur est disponible pour debloquer, pas pour donner les reponses.

---

## Phase 1 - Decouverte et analyse (20 min)

### Tache 1.1 : Lancer l'application

```bash
dotnet restore src/SecureBank/SecureBank.csproj
dotnet run --project src/SecureBank/SecureBank.csproj
```

### Tache 1.2 : Explorer les endpoints

```bash
# Health check
curl http://localhost:5000/api/health

# Liste des utilisateurs
curl http://localhost:5000/api/users

# Debug (que remarquez-vous ?)
curl http://localhost:5000/api/debug
```

### Tache 1.3 : Tester l'injection SQL

```bash
# Recherche normale
curl "http://localhost:5000/api/users/search?username=alice"

# Tentative d'injection - que se passe-t-il ?
curl "http://localhost:5000/api/users/search?username=%27%20OR%20%271%27%3D%271"
```

### Tache 1.4 : Tester l'endpoint config

```bash
curl -X POST http://localhost:5000/api/config \
  -H "Content-Type: text/plain" \
  -d "app_name: SecureBank
version: 1.0"
```

### Tache 1.5 : Analyser les fichiers

Examinez attentivement :
- `.env` - Quels secrets sont exposes ?
- `.gitignore` - Que manque-t-il ?
- `Dockerfile` - Quels problemes voyez-vous ?
- `SecureBank.csproj` - Les packages sont-ils a jour ? Y a-t-il des packages inutiles ou risques ?
- `pipelines/azure-pipelines.yml` - Quels controles manquent ?

**Livrable** : liste de toutes les vulnerabilites identifiees (minimum 8).

---

## Phase 2 - Correction du code (20 min)

### Tache 2.1 : Corriger l'injection SQL

Dans `Controllers/UsersController.cs`, modifiez la methode `SearchUser()` pour utiliser des requetes parametrees.

**Indice** : remplacez la concatenation par `cmd.Parameters.AddWithValue("@username", username)`

### Tache 2.2 : Securiser la deserialisation YAML

Dans `Controllers/ConfigController.cs`, la deserialisation vers `object` est dangereuse. Creez une classe typee (`AppConfig`) et deserialisez vers ce type explicite.

**Indice** : `deserializer.Deserialize<AppConfig>(rawYaml)` au lieu de `Deserialize<object>`

### Tache 2.3 : Securiser l'endpoint debug

L'endpoint `/api/debug` ne doit plus exposer de secrets. Options :
- Le supprimer
- Le restreindre a l'environnement Development
- Retirer toute information sensible

### Tache 2.4 : Corriger la gestion des secrets

1. Ajoutez `.env` au `.gitignore`
2. Verifiez que `.env.example` ne contient aucun secret
3. Reflexion : en Azure, comment gerer les secrets ? (Azure Key Vault, App Configuration, Pipeline Variables)

**Livrable** : code corrige, verifiable en relancant l'application.

---

## Phase 3 - Securiser le Dockerfile (15 min)

### Tache 3.1 : Corriger le Dockerfile

Creez un `Dockerfile.secure` qui :

1. **Utilise un multi-stage build** : `sdk` pour le build, `aspnet` pour le runtime
2. **Utilise des images versionnees** : `mcr.microsoft.com/dotnet/aspnet:8.0-alpine`
3. **Cree un utilisateur non-root**
4. **Copie selectivement** : uniquement le code source, puis le binaire publie
5. **Ajoute un .dockerignore** : excluez `.env`, `.git/`, etc.

### Tache 3.2 : Tester le build

```bash
docker build -f Dockerfile.secure -t securebank:secure .
docker run -p 5000:5000 securebank:secure
```

Verifiez :
```bash
curl http://localhost:5000/api/health

# Pas de fichier .env dans le container ?
docker run securebank:secure ls -la /app/
```

**Livrable** : Dockerfile securise fonctionnel.

---

## Phase 4 - Pipeline Azure DevOps securise (25 min)

### Tache 4.1 : Ajouter le scan des secrets (Gitleaks)

Ajoutez un job dans le pipeline qui :
- Clone avec `fetchDepth: 0` (historique complet)
- Execute Gitleaks via Docker
- Archive le rapport SARIF
- Bloque si des secrets sont detectes

### Tache 4.2 : Ajouter l'analyse SAST (SonarCloud)

Ajoutez un job qui :
- Prepare SonarCloud avec `SonarCloudPrepare@3`
- Build le projet
- Execute l'analyse `SonarCloudAnalyze@3`
- Publie les resultats

**Alternative** : utiliser `MicrosoftSecurityDevOps@1` (tout-en-un)

### Tache 4.3 : Ajouter l'audit SCA (dotnet list package)

Ajoutez un job qui :
- Execute `dotnet list package --vulnerable --include-transitive`
- Bloque si des vulnerabilites sont trouvees
- Archive le rapport

### Tache 4.4 : Ajouter le scan container (Trivy)

Ajoutez un job qui :
- Build l'image Docker securisee
- Execute Trivy avec severite CRITICAL,HIGH
- Bloque si des vulnerabilites critiques sont trouvees
- Archive le rapport SARIF

### Tache 4.5 : Orchestrer le pipeline

Organisez en **stages** pour que :
1. Les scans de securite s'executent en parallele (stage SecurityScans)
2. Le build ne demarre que si les scans passent (`dependsOn`)
3. Le scan container s'execute apres le build
4. Le deploiement necessite que tout soit vert + branche main uniquement

**Livrable** : fichier `azure-pipelines-secure.yml` complet.

---

## Phase 5 - Validation (10 min)

### Checklist de validation

- [ ] L'injection SQL ne fonctionne plus
- [ ] La deserialisation YAML est securisee (type explicite)
- [ ] `/api/debug` ne retourne plus de secrets
- [ ] `.env` est dans le `.gitignore`
- [ ] Le Dockerfile utilise un multi-stage build
- [ ] Le Dockerfile utilise des images versionnees (alpine)
- [ ] Le Dockerfile utilise un utilisateur non-root
- [ ] Le `.dockerignore` exclut `.env` et `.git/`
- [ ] Le pipeline inclut Gitleaks (secrets)
- [ ] Le pipeline inclut SonarCloud ou MSDO (SAST)
- [ ] Le pipeline inclut dotnet audit (SCA)
- [ ] Le pipeline inclut Trivy (container scan)
- [ ] Le pipeline bloque sur les vulnerabilites critiques

---

## Phase BONUS - Shift Left : Pre-commit hooks (15 min)

### Objectif

Mettre en place des hooks Git qui bloquent les problemes **avant meme que le code soit commite**.

### Tache BONUS.1 : Installer pre-commit

```bash
pip3 install pre-commit
```

### Tache BONUS.2 : Creer le fichier `.pre-commit-config.yaml`

Integrez :

1. **Gitleaks** - Detection de secrets
   - Repo : `https://github.com/gitleaks/gitleaks`
2. **detect-private-key** - Cles privees
   - Repo : `https://github.com/pre-commit/pre-commit-hooks`
3. **no-commit-to-branch** - Empeche les commits directs sur `main`
4. **Hook local Roslyn** - `dotnet build -warnaserror` sur les fichiers `.cs`

### Tache BONUS.3 : Activer et tester

```bash
pre-commit install

# Tester avec un secret
echo "GITHUB_TOKEN=ghp_ABCDEFghijklmnopqrstuvwxyz0123456789" > test.txt
git add test.txt
git commit -m "test"
# Le commit doit etre BLOQUE
```

### Tache BONUS.4 (optionnel) : Roslyn Analyzers dans Visual Studio

Ajoutez dans le `.csproj` :
```xml
<EnableNETAnalyzers>true</EnableNETAnalyzers>
<AnalysisLevel>latest-All</AnalysisLevel>
<TreatWarningsAsErrors>true</TreatWarningsAsErrors>
```

Les warnings de securite apparaissent directement dans l'editeur (squiggles) et bloquent le build.

**Livrable** : pre-commit fonctionnel, demo d'un commit bloque.

---

## Bareme indicatif

| Phase                     | Points  |
|---------------------------|---------|
| Identification des vulns  | /20     |
| Correction du code        | /25     |
| Dockerfile securise       | /20     |
| Pipeline Azure DevOps     | /25     |
| Qualite et rigueur        | /10     |
| **BONUS - Pre-commit**    | **/10** |
| **Total**                 | **/110**|

---

## Besoin d'aide ?

- **Niveau 1** : Relisez les commentaires dans le code source
- **Niveau 2** : Consultez les indices dans chaque tache
- **Niveau 3** : Demandez au formateur
