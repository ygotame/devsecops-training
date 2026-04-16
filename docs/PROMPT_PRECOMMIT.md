# Prompt AI - Generer un .pre-commit-config.yaml pour .NET

Copiez ce prompt dans Copilot, ChatGPT ou Claude pour generer
un fichier pre-commit adapte a votre projet .NET.

---

## Prompt

```
Tu es un expert DevSecOps specialise en .NET et securite applicative.

Genere un fichier .pre-commit-config.yaml complet pour un projet .NET/C# avec les hooks suivants :

## Hooks requis

1. **Gitleaks** (repo: gitleaks/gitleaks) - detecter les secrets (tokens, cles API, mots de passe) dans les fichiers commites
2. **detect-private-key** (repo: pre-commit/pre-commit-hooks) - detecter les cles privees SSH/PEM
3. **check-added-large-files** (repo: pre-commit/pre-commit-hooks) - bloquer les fichiers > 500KB
4. **no-commit-to-branch** (repo: pre-commit/pre-commit-hooks) - bloquer les commits directs sur main
5. **Checkov** (repo: bridgecrewio/checkov) - scanner les Dockerfile pour les misconfigurations (latest, root, no healthcheck). Ne declencher que sur les fichiers Dockerfile.
6. **Hook local : Roslyn Security Analyzers** - executer `dotnet build` avec `-warnaserror` sur le .csproj du projet. Ne declencher que sur les fichiers .cs et .csproj. Ne pas passer les noms de fichiers.
7. **Hook local : NuGet Vulnerability Audit** - executer `dotnet list package --vulnerable --include-transitive` et bloquer si des packages vulnerables sont trouves. Ne declencher que sur les fichiers .csproj. Script bash qui parse la sortie et cherche "has the following vulnerable packages".
8. **Hook local : Smoke test** (stage pre-push uniquement) - executer `dotnet build` en mode quiet. Ne declencher que sur .cs et .csproj.

## Contraintes

- Utiliser les dernieres versions stables de chaque repo
- Le chemin du .csproj est : src/MonProjet/MonProjet.csproj (a adapter selon le projet)
- Les hooks locaux utilisent `language: system`
- Le hook NuGet audit utilise `language: system` avec `entry: bash` et `args: [-c, ...]`
- Le smoke test ne se declenche qu'au `git push`, pas au `git commit`
- Format YAML propre avec des commentaires en francais par section

## Sortie attendue

Un seul fichier .pre-commit-config.yaml pret a copier-coller.
```

---

## Utilisation

1. Copiez le prompt ci-dessus dans votre outil AI
2. Remplacez `src/MonProjet/MonProjet.csproj` par le chemin de votre projet
3. Sauvegardez le resultat dans `.pre-commit-config.yaml` a la racine du repo
4. Executez :

```bash
pip install pre-commit
pre-commit install
dotnet restore src/MonProjet/MonProjet.csproj
```

5. Testez :

```bash
pre-commit run --all-files
```

---

## Ce que chaque hook bloque

| Hook | Declencheur | Ce qu'il detecte |
|------|-------------|------------------|
| Gitleaks | tout fichier | Secrets, tokens, cles API |
| detect-private-key | tout fichier | Cles privees SSH/PEM |
| check-added-large-files | tout fichier | Fichiers > 500KB |
| no-commit-to-branch | toujours | Commit direct sur main |
| Checkov | Dockerfile | Image latest, root, no healthcheck |
| Roslyn | *.cs, *.csproj | Packages NuGet vulns, code issues |
| NuGet Audit | *.csproj | CVE dans les dependances |
| Smoke test | *.cs, *.csproj | Build casse (pre-push seulement) |
