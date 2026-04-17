# ============================================================
# OPA/Conftest - Politique de securite Dockerfile
# Usage : conftest test Dockerfile
# ============================================================

package main

# Bloquer l'utilisation de 'latest'
deny[msg] {
    input[i].Cmd == "from"
    val := input[i].Value
    contains(val[0], ":latest")
    msg := sprintf("BLOQUE: Image 'latest' interdite. Utilisez une version specifique. Ligne: %d", [i])
}

# Bloquer l'absence de USER
deny[msg] {
    not user_defined
    msg := "BLOQUE: Aucun USER defini. Le container tourne en root."
}

user_defined {
    input[i].Cmd == "user"
}

# Bloquer COPY . .
deny[msg] {
    input[i].Cmd == "copy"
    val := input[i].Value
    val[0] == "."
    msg := sprintf("BLOQUE: 'COPY . .' copie tout le repo incluant les secrets. Ligne: %d", [i])
}

# Bloquer l'absence de HEALTHCHECK
deny[msg] {
    not healthcheck_defined
    msg := "ATTENTION: Aucun HEALTHCHECK defini."
}

healthcheck_defined {
    input[i].Cmd == "healthcheck"
}
