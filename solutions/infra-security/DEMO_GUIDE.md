# Demo Infra Security - Checkov + Falco

## Demo 1 : Checkov — Detection de drift de configuration

### Installation
```bash
pip3 install checkov
```

### Etape 1 : Scanner le Dockerfile VULNERABLE
```bash
checkov -f Dockerfile --framework dockerfile --compact --quiet
```

Resultat attendu — 3 FAILED :
- CKV_DOCKER_7 : image `latest` non versionnee
- CKV_DOCKER_2 : pas de HEALTHCHECK
- CKV_DOCKER_3 : pas de USER (root)

### Etape 2 : Scanner le Dockerfile SECURISE
```bash
checkov -f solutions/Dockerfile.secure --framework dockerfile --compact --quiet
```

Resultat attendu : **0 FAILED**, 82 passed.

### Etape 3 : Scanner tout le projet
```bash
checkov -d . --compact --quiet
```

Ceci scanne Dockerfiles + pipelines + IaC.

### Message cle
"Checkov detecte les misconfigurations AVANT le deploiement. 
C'est du IaC scanning — meme principe que SAST mais pour 
l'infrastructure. Integrable dans le pipeline CI/CD."

---

## Demo 2 : Falco — Detection runtime

### Contexte
Falco surveille les containers en cours d'execution et detecte 
les comportements anormaux : shell access, lecture de fichiers 
sensibles, installation de packages, connexions reseau suspectes.

### Sur Linux (production / VM de demo)
```bash
# Installer Falco
curl -fsSL https://falco.org/repo/falcosecurity-packages.asc | \
  sudo gpg --dearmor -o /usr/share/keyrings/falco-archive-keyring.gpg
echo "deb [signed-by=/usr/share/keyrings/falco-archive-keyring.gpg] \
  https://download.falco.org/packages/deb stable main" | \
  sudo tee /etc/apt/sources.list.d/falcosecurity.list
sudo apt-get update && sudo apt-get install -y falco

# Lancer Falco avec les regles custom
sudo falco -r solutions/infra-security/falco/falco-rules.yaml
```

### Sur macOS (simulation de demo sans Falco)
Falco necessite un kernel Linux. Sur Mac, on simule les scenarios 
d'attaque et on montre ce que Falco DETECTERAIT.

#### Scenario A : Shell dans le container
```bash
# Terminal 1 : Montrer l'attaque
docker exec -it securebank bash

# Ce que Falco afficherait :
# ALERTE: Shell detecte dans le container 
# (user=root command=bash container=securebank)
```

#### Scenario B : Lecture de fichiers sensibles
```bash
docker exec securebank cat /etc/shadow
docker exec securebank cat /app/.env

# Ce que Falco afficherait :
# ALERTE CRITIQUE: Lecture fichier sensible 
# (file=/etc/shadow container=securebank)
```

#### Scenario C : Installation de packages (persistence)
```bash
docker exec securebank pip install cryptominer-fake

# Ce que Falco afficherait :
# ALERTE: Package manager execute dans le container
# (command=pip install cryptominer-fake)
```

#### Scenario D : Exfiltration de donnees
```bash
docker exec securebank python -c \
  "import urllib.request; print(urllib.request.urlopen('https://ifconfig.me').read().decode())"

# Ce que Falco afficherait :
# ALERTE: Connexion sortante suspecte
# (connection=ifconfig.me container=securebank)
```

### Message cle
"Le pipeline CI/CD detecte les problemes AVANT le deploiement. 
Falco detecte les attaques PENDANT l'execution. C'est la derniere 
ligne de defense. Si un attaquant passe le pipeline, Falco le voit."

---

## Schema Defense in Depth

```
    Code           Build              Deploy            Runtime
     |               |                  |                  |
  Pre-commit    Pipeline CI/CD     Checkov/OPA          Falco
  (Gitleaks)    (SonarCloud        (config drift)    (runtime alerts)
  (Roslyn)       Trivy              (policy gate)    (shell detection)
                 Gitleaks                             (file monitoring)
                 dotnet audit)                        (network monitoring)
     |               |                  |                  |
   SHIFT LEFT ←←←←←←←←←←←←←←←←←←←←←←←←←←←←←→→→→→ RUNTIME
```

---

## Integration dans le pipeline Azure DevOps

```yaml
# Ajouter apres le build, avant le deploy
- job: InfraSecurityScan
  displayName: 'IaC Security (Checkov)'
  steps:
    - script: |
        pip install checkov
        checkov -d . --framework dockerfile --compact --quiet
        checkov -d . --framework azure_pipelines --compact --quiet
      displayName: 'Run Checkov'
      failOnStderr: true
```
