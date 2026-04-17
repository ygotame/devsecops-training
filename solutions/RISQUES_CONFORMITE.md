# Mapping Risques & Conformite - Atelier DevSecOps (C# / Azure DevOps)

## Tableau recapitulatif pour l'auditeur

| # | Vulnerabilite | Severite | Loi 25 | SOC 2 | ISO 27001 | Preuve pipeline |
|---|---------------|----------|--------|-------|-----------|-----------------|
| V1 | Injection SQL (.NET) | CRITIQUE | Art. 3.1, 12 | CC6.1, CC6.6 | A.14.2.5 | SonarCloud SARIF |
| V2 | YAML deserialisation | HAUTE | Art. 3.1 | CC6.6, CC7.1 | A.12.6.1 | SonarCloud SARIF |
| V3 | Secrets endpoint | HAUTE | Art. 3.1, 12 | CC6.1, CC6.7 | A.9.4.1 | SonarCloud SARIF |
| V4 | .env versionne | CRITIQUE | Art. 3.1 | CC6.1, CC6.7 | A.9.2.4 | Gitleaks SARIF |
| V5 | .gitignore incomplet | HAUTE | Art. 3.1 | CC6.1 | A.9.2.4 | Gitleaks SARIF |
| V6 | .env dans Docker | HAUTE | Art. 3.1 | CC6.1, CC8.1 | A.14.2.1 | Trivy SARIF |
| V7 | NuGet packages vulns | HAUTE-CRIT | Art. 3.1 | CC7.1, CC8.1 | A.12.6.1 | dotnet audit |
| V8 | Image sdk:latest | MOYENNE | Art. 3.1 | CC6.8, CC8.1 | A.12.1.4 | Trivy SARIF |
| V9 | Root dans Docker | HAUTE | Art. 3.1 | CC6.8 | A.12.1.4 | Trivy SARIF |
| V10 | COPY . . | HAUTE | Art. 3.1 | CC6.1 | A.14.2.1 | Trivy SARIF |
| V11 | Pipeline sans secu | CRITIQUE | Art. 3.1, 3.4 | CC7.1, CC8.1 | A.14.2.5 | Pipeline YAML |

---

## Details par vulnerabilite

### V1 - Injection SQL

**Risque business** : Exfiltration massive de donnees personnelles. Notification obligatoire CAI (Loi 25).

**Controles** : Requetes parametrees (`@param`), ORM (Entity Framework), SAST (SonarCloud), revue de code.

**Preuves** : Rapport SonarCloud zero injection, pipeline logs, politique de dev securise.

---

### V4/V5 - Secrets versionnes

**Risque business** : Compromission des services Azure (Storage, AD), systemes de paiement (Stripe).

**Controles specifiques Azure** :
- Azure Key Vault pour les secrets applicatifs
- Azure Pipeline Variables (`isSecret: true`) pour le CI/CD
- Managed Identity pour l'authentification service-to-service (zero secret)
- Gitleaks dans le pipeline + pre-commit

**Preuves** : Rapport Gitleaks, configuration Key Vault, logs de rotation des secrets.

---

### V7 - Dependances NuGet vulnerables

**Controles specifiques .NET** :
- `dotnet list package --vulnerable --include-transitive` (natif SDK)
- NuGet Audit (active par defaut dans .NET 8+)
- Dependabot ou Renovate pour les PRs automatiques
- SBOM via `dotnet tool install --global Microsoft.Sbom.DotNetTool`

**SLA** : Critique = 24h, Haute = 7 jours, Moyenne = 30 jours.

---

## Synthese par cadre

### Loi 25

| Article | Vulnerabilites |
|---------|----------------|
| Art. 3.1 - Mesures de securite raisonnables | V1-V11 (toutes) |
| Art. 3.4 - Evaluation des risques | V11 (pipeline = preuve de processus) |
| Art. 12 - Notification d'incident | V1, V3, V4 (risque d'incident eleve) |

### SOC 2

| Critere | Vulnerabilites |
|---------|----------------|
| CC6.1 - Controle d'acces logique | V1, V3-V6, V8-V10 |
| CC6.6 - Protection contre les menaces | V1, V2 |
| CC6.7 - Acces privilegies | V3-V5, V9 |
| CC6.8 - Protection infrastructure | V8-V10 |
| CC7.1 - Detection vulnerabilites | V7, V11 |
| CC8.1 - Gestion des changements | V6-V11 |

### ISO 27001

| Controle | Vulnerabilites |
|----------|----------------|
| A.9.2.4 - Authentifications secretes | V4, V5 |
| A.9.4.1 - Restriction d'acces | V3 |
| A.12.1.4 - Separation des environnements | V8-V10 |
| A.12.6.1 - Gestion des vulnerabilites | V2, V7 |
| A.14.2.1 - Developpement securise | V6, V8-V10 |
| A.14.2.5 - Ingenierie securisee | V1, V2, V11 |
| A.14.2.8 - Tests de securite | V11 |
