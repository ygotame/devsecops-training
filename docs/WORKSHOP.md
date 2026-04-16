# Consignes Participants - Atelier DevSecOps AppSec

## Objectifs de l'atelier

A la fin de cet atelier, vous serez capables de :

1. **Identifier** les vulnérabilités courantes dans une application Python/Flask
2. **Corriger** les failles de sécurité dans le code, la configuration et les dépendances
3. **Sécuriser** un Dockerfile pour la production
4. **Construire** un pipeline CI/CD intégrant des contrôles de sécurité automatisés
5. **Comprendre** le lien entre les vulnérabilités techniques et les exigences de conformité

---

## Contexte

Vous rejoignez l'équipe SecureBank. L'application a été livrée en urgence. Un audit de sécurité interne a révélé des problèmes critiques. Vous avez 1h30 pour sécuriser l'ensemble.

---

## Mode de travail

**Challenge semi-autonome** : vous travaillez en binôme ou individuellement. Le formateur est disponible pour débloquer, pas pour donner les réponses.

---

## Phase 1 - Découverte et analyse (20 min)

### Tâche 1.1 : Lancer l'application

```bash
pip install -r requirements.txt
python app/main.py
```

### Tâche 1.2 : Explorer les endpoints

Testez chaque endpoint avec `curl` ou un outil comme Postman/Insomnia.

```bash
# Health check
curl http://localhost:5000/api/health

# Liste des utilisateurs
curl http://localhost:5000/api/users

# Debug (que remarquez-vous ?)
curl http://localhost:5000/api/debug
```

### Tâche 1.3 : Tester l'injection SQL

```bash
# Recherche normale
curl "http://localhost:5000/api/users/search?username=alice"

# Tentative d'injection - que se passe-t-il ?
curl "http://localhost:5000/api/users/search?username=' OR '1'='1"
```

### Tâche 1.4 : Tester la désérialisation YAML

```bash
# Configuration normale
curl -X POST http://localhost:5000/api/config \
  -H "Content-Type: text/plain" \
  -d "app_name: SecureBank
version: 1.0"

# Payload dangereux (NE PAS exécuter en dehors du lab)
# !!python/object/apply:os.system ['echo PWNED']
```

### Tâche 1.5 : Analyser les fichiers

Examinez attentivement :
- `.env` - Quels secrets sont exposés ?
- `.gitignore` - Que manque-t-il ?
- `Dockerfile` - Quels problèmes voyez-vous ?
- `requirements.txt` - Les versions sont-elles à jour ?
- `.github/workflows/ci.yml` - Quels contrôles manquent ?

**Livrable** : liste de toutes les vulnérabilités identifiées (minimum 8).

---

## Phase 2 - Correction du code (20 min)

### Tâche 2.1 : Corriger l'injection SQL

Dans `app/main.py`, modifiez la fonction `search_user()` pour utiliser des requêtes paramétrées.

**Indice** : remplacez la concaténation par des placeholders `?`

### Tâche 2.2 : Corriger le chargement YAML

Remplacez `yaml.load()` par la version sécurisée.

**Indice** : `yaml.safe_load()` refuse les tags Python dangereux.

### Tâche 2.3 : Sécuriser l'endpoint debug

L'endpoint `/api/debug` ne doit plus exposer de secrets. Options :
- Le supprimer
- Le restreindre à l'environnement de développement
- Retirer toute information sensible

### Tâche 2.4 : Corriger la gestion des secrets

1. Ajoutez `.env` au `.gitignore`
2. Vérifiez que `.env.example` ne contient aucun secret
3. Réfléchissez : comment gérer les secrets en production ? (GitHub Secrets, Vault, etc.)

**Livrable** : code corrigé, vérifiable en relançant l'application.

---

## Phase 3 - Sécuriser le Dockerfile (15 min)

### Tâche 3.1 : Corriger le Dockerfile

Créez un `Dockerfile.secure` qui :

1. **Utilise une image versionnée** : remplacez `python:latest` par `python:3.12-slim`
2. **Crée un utilisateur non-root** : ajoutez un utilisateur dédié
3. **Copie sélectivement** : copiez uniquement `app/` et `requirements.txt`
4. **Ajoute un .dockerignore** : excluez `.env`, `.git/`, `docs/`, etc.

### Tâche 3.2 : Tester le build

```bash
docker build -f Dockerfile.secure -t securebank:secure .
docker run -p 5000:5000 securebank:secure
```

Vérifiez :
```bash
# L'app fonctionne ?
curl http://localhost:5000/api/health

# Pas de fichier .env dans le container ?
docker run securebank:secure ls -la /app/
```

**Livrable** : Dockerfile sécurisé fonctionnel.

---

## Phase 4 - Pipeline CI/CD sécurisé (25 min)

### Tâche 4.1 : Ajouter le scan des secrets (Gitleaks)

Ajoutez un job dans le pipeline GitHub Actions qui :
- Clone avec `fetch-depth: 0` (historique complet)
- Exécute Gitleaks
- Bloque le pipeline si des secrets sont détectés
- Archive le rapport

### Tâche 4.2 : Ajouter l'analyse SAST (CodeQL)

Ajoutez un job qui :
- Initialise CodeQL pour Python
- Utilise les queries `security-and-quality`
- Upload les résultats en SARIF

### Tâche 4.3 : Ajouter l'audit SCA (pip-audit)

Ajoutez un job qui :
- Installe `pip-audit`
- Scanne `requirements.txt`
- Génère un rapport JSON
- Bloque si des vulnérabilités sont trouvées

### Tâche 4.4 : Ajouter le scan container (Trivy)

Ajoutez un job qui :
- Build l'image Docker sécurisée
- Exécute Trivy avec severité CRITICAL,HIGH
- Bloque le pipeline si des vulnérabilités critiques sont trouvées
- Archive le rapport SARIF

### Tâche 4.5 : Orchestrer le pipeline

Organisez les jobs pour que :
1. Les scans de sécurité s'exécutent en parallèle
2. Le build ne démarre que si les scans passent (`needs:`)
3. Le scan container s'exécute après le build
4. Le déploiement nécessite que tout soit vert

**Livrable** : fichier `ci-secure.yml` complet et fonctionnel.

---

## Phase 5 - Validation (10 min)

### Checklist de validation

- [ ] L'injection SQL ne fonctionne plus
- [ ] `yaml.load` remplacé par `yaml.safe_load`
- [ ] `/api/debug` ne retourne plus de secrets
- [ ] `.env` est dans le `.gitignore`
- [ ] Le Dockerfile utilise une image versionnée
- [ ] Le Dockerfile utilise un utilisateur non-root
- [ ] Le `.dockerignore` exclut `.env` et `.git/`
- [ ] Le pipeline inclut Gitleaks (secrets)
- [ ] Le pipeline inclut CodeQL (SAST)
- [ ] Le pipeline inclut pip-audit (SCA)
- [ ] Le pipeline inclut Trivy (container scan)
- [ ] Le pipeline bloque sur les vulnérabilités critiques

---

## Phase BONUS - Shift Left : Pre-commit hooks (15 min)

L'objectif du pipeline CI/CD est de bloquer les vulnerabilites avant le deploiement. Mais pourquoi attendre le push ? Avec les **pre-commit hooks**, on bloque les problemes **avant meme que le code soit commite**.

### Objectif

Mettre en place un systeme de hooks Git qui bloque automatiquement :
- Les secrets commites par erreur
- Les vulnerabilites de code Python detectables statiquement
- Les dependances vulnerables connues
- Les cles privees ajoutees par accident

### Tache BONUS.1 : Installer pre-commit

```bash
pip install pre-commit
```

### Tache BONUS.2 : Creer le fichier `.pre-commit-config.yaml`

Creez un fichier `.pre-commit-config.yaml` a la racine du projet qui integre :

1. **Gitleaks** - Detection de secrets (cles API, mots de passe, tokens)
   - Repo : `https://github.com/gitleaks/gitleaks`
2. **Bandit** - Analyse statique de securite pour Python (SAST)
   - Repo : `https://github.com/PyCQA/bandit` (rev: `1.9.4`)
   - Doit scanner les fichiers Python et bloquer sur les issues de securite
3. **detect-private-key** - Detecte les cles privees dans les fichiers
   - Repo : `https://github.com/pre-commit/pre-commit-hooks`
4. **no-commit-to-branch** - Empeche les commits directs sur `main`
   - Meme repo que ci-dessus

### Tache BONUS.3 : Activer les hooks

```bash
pre-commit install
```

### Tache BONUS.4 : Tester le blocage

Essayez de commiter un fichier contenant un secret :

```bash
echo "AWS_SECRET_ACCESS_KEY=wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY" > test_secret.txt
git add test_secret.txt
git commit -m "test"
```

Le commit doit etre **bloque** par Gitleaks.

Ensuite, essayez de commiter le fichier `app/main.py` (non corrige) :

```bash
git add app/main.py
git commit -m "test"
```

Bandit doit signaler les problemes de securite.

### Tache BONUS.5 (optionnel) : Integration VS Code

Configurez VS Code pour que les hooks se declenchent visuellement :

1. Installez l'extension **Git Lens** ou **Error Lens**
2. Ouvrez le terminal integre VS Code (`` Ctrl+` ``)
3. Lancez `pre-commit run --all-files` pour voir les resultats dans le terminal
4. Les commits via l'interface Git de VS Code (panneau Source Control) declenchent automatiquement les hooks

**Livrable** : fichier `.pre-commit-config.yaml` fonctionnel, demo d'un commit bloque.

---

## Bareme indicatif

| Phase                     | Points |
|---------------------------|--------|
| Identification des vulns  | /20    |
| Correction du code        | /25    |
| Dockerfile securise       | /20    |
| Pipeline CI/CD securise   | /25    |
| Qualite et rigueur        | /10    |
| **BONUS - Pre-commit**    | **/10** |
| **Total**                 | **/110** |

---

## Besoin d'aide ?

- **Niveau 1** : Relisez les commentaires dans le code source
- **Niveau 2** : Consultez les indices dans chaque tache
- **Niveau 3** : Demandez au formateur
