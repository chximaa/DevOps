# Registre de modèles ML — Devoirs 1 à 4

**Développement d’APIs et SDLC · Master Data et IA · 2026–2027**

EL Jahidi Aya et EL Mehdaoui Chaimaa · Encadrant : Prof. Driss Allaki

Ce dépôt retrace les quatre étapes du projet. Une seule application Spring Boot
permet de gérer les utilisateurs, de publier leurs modèles et de consulter le registre.

| Devoir | Réalisation |
| --- | --- |
| [1 — API REST](#devoir-1) | Gestion des utilisateurs, validation, pagination et stockage H2. |
| [2 — CI/CD](#devoir-2) | Tests et construction avec Maven, publication Docker sur GHCR et déploiement automatique. |
| [3 — Amélioration de l’API](#devoir-3) | Modèles ML, fonctions HTTP avancées, Swagger, application Vue et GraphQL. |
| [4 — Optimisation et DevSecOps](#devoir-4) | Cache Maven, contrôles de commits, scans, gestion des risques et alertes. |

## Démarrage local

Installer le JDK 25. Le dépôt fournit le wrapper Maven ; aucune installation
séparée de Maven ou de H2 n’est nécessaire. Depuis la racine, sous PowerShell :

```powershell
.\mvnw.cmd -B package
java -jar target/demo-0.0.1-SNAPSHOT.jar
```

Sous Linux, utiliser `./mvnw -B package`. Par défaut, les données sont dans
`./data/registry`. Pour une démonstration isolée, ajouter
`--spring.datasource.url=jdbc:h2:mem:demo` à la commande Java.

Vérifier le démarrage avec [GET /users](http://localhost:8080/users).
Si Docker occupe déjà le port 8080, ajouter `--server.port=8093` à la commande
Java et adapter les URL des exemples.

<a id="devoir-1"></a>
## Devoir 1 — Développement de l’API REST

Le premier devoir porte sur les utilisateurs du registre. Le
[contrôleur](src/main/java/com/example/demo/controller/UserController.java)
reçoit les requêtes et le [service](src/main/java/com/example/demo/service/UserService.java)
applique les règles métier. Spring Data JPA assure la persistance dans H2.

| Méthode et chemin | Résultat |
| --- | --- |
| `POST /users` | Crée un compte et renvoie son identifiant avec le statut 201. |
| `GET /users?page=1&limit=10` | Liste les profils abrégés, sans adresse e-mail, par date d’inscription par défaut. |
| `GET /users/{id}` | Renvoie la fiche complète d’un utilisateur. |
| `PATCH /users/{id}` | Modifie uniquement les champs fournis. L’adresse e-mail ne peut pas changer. |
| `DELETE /users/{id}` | Supprime le compte et renvoie son identifiant. |

### Essayer le cycle complet

Dans un second terminal PowerShell, utiliser [user.json](user.json) pour créer
un compte de test. La dernière commande supprime uniquement le compte créé par cet exemple.

```powershell
$api = 'http://localhost:8080'
& {
    $ErrorActionPreference = 'Stop'
    $user = Invoke-RestMethod -Method Post -Uri "$api/users" -ContentType 'application/json' -InFile ./user.json
    $fiche = "$api/users/$($user.id)"
    Invoke-RestMethod -Uri "$api/users?page=1&limit=10"
    Invoke-RestMethod -Uri $fiche
    Invoke-RestMethod -Method Patch -Uri $fiche -ContentType 'application/json' -Body '{"organization":"INPT"}'
    Invoke-RestMethod -Method Delete -Uri $fiche
}
```

Le prénom, le nom et une adresse e-mail unique sont obligatoires. Le serveur
renvoie `400` pour une requête invalide, `404` pour un identifiant inexistant
et `409` pour une adresse déjà enregistrée. Depuis le devoir 3, il refuse aussi
la suppression d’un propriétaire tant que des modèles lui sont rattachés.

<a id="devoir-2"></a>
## Devoir 2 — Pipeline CI/CD

Chaque push sur `main` déclenche le [workflow GitHub Actions](.github/workflows/ci-cd.yml).
Le devoir 2 a introduit les trois étapes suivantes. Le devoir 4 y ajoute un contrôle
avant publication et exclut les changements purement documentaires du déploiement.

1. **Build** — sur Ubuntu, Maven compile le code, exécute les tests et produit le JAR.
2. **Package** — le [Dockerfile](Dockerfile) accepte le JAR testé par Maven ou
   compile les sources pour une construction autonome. GitHub Actions publie l’image
   `ghcr.io/chximaa/devops` avec deux étiquettes : le SHA complet du commit et `latest`.
3. **Deploy** — le runner Windows auto-hébergé récupère l’image du commit et lance
   [Docker Compose](docker-compose.yml). Le volume `registry-data` conserve la base H2
   entre les déploiements. Le contrôle de disponibilité vérifie `/users` et, depuis
   le devoir 3, `/v2/models`.

Le déploiement nécessite un runner en ligne, un moteur Docker actif et un accès
en lecture à l’image GHCR. [Consulter les exécutions du pipeline](https://github.com/chximaa/DevOps/actions).

### Vérifier le déploiement

Sur la machine du runner, depuis la racine du dépôt :

```powershell
$env:IMAGE_NAME = 'chximaa/devops'
docker compose ps
docker inspect registry-api --format '{{.Config.Image}}'
curl.exe -i http://localhost:8080/version
curl.exe -i http://localhost:8080/users
curl.exe -i http://localhost:8080/v2/models
```

Comparer le tag affiché par `docker inspect` au SHA du commit dans GitHub Actions.
La réponse de `/version` indique la version de l’API, pas le commit déployé.

<a id="devoir-3"></a>
## Devoir 3 — Amélioration de l’API REST

Un utilisateur peut publier un modèle avec `POST /v2/models` en fournissant
`name`, `framework`, `version` et son identifiant dans `owner`. Les opérations
`GET`, `PATCH` et `DELETE` sur `/v2/models/{id}` permettent de consulter, modifier
et supprimer le modèle. Le propriétaire ne peut pas être modifié.

- [Application Vue](http://localhost:8080/) : recherche, tri, filtre et navigation.
- [Swagger UI](http://localhost:8080/swagger-ui.html) : 11 opérations REST.
  [Contrat OpenAPI](src/main/resources/static/openapi.yaml).
- [GraphiQL](http://localhost:8080/graphiql) et [schéma GraphQL](src/main/resources/graphql/schema.graphqls).

### Démonstration HTTP

Dans un second terminal, avec Python 3.9+ (bibliothèque standard) :

```powershell
python scripts/demo.py --keep
Start-Process target/journal.html
```

Le script crée un utilisateur et cinq modèles. Sans `--keep`, il vérifie aussi les suppressions
et retire ses propres données. Pour un autre port, ajouter `--url http://localhost:8093`.
Le journal local affiche une sélection des champs et permet de déplier chaque corps complet.
Les liens HATEOAS `prev` et `next` permettent de parcourir les résultats sans
reconstruire les filtres. Les exemples suivants illustrent les deux méthodes de
versionnement, la négociation JSON/XML et la compression gzip/deflate :

```powershell
curl.exe -i "http://localhost:8080/v2/models?framework=pytorch&q=vision&sort=name&direction=desc&limit=2"
curl.exe -i "http://localhost:8080/models?offset=1&limit=2" -H "X-API-Version: 2"
curl.exe -i --compressed http://localhost:8080/version -H "Accept: application/xml;q=1,application/json;q=0.5" -H "Accept-Language: fr" -H "Accept-Encoding: deflate;q=1,gzip;q=0.3"
```

La v2 est aussi la version par défaut des URL historiques. `page` commence à 1,
`offset` à 0 : choisir un seul des deux. La limite est de 1 à 100, par défaut 10.
Les champs ISO restent lisibles par les programmes ; les champs suffixés par
`Display` suivent la langue du client. Le cache privé revalide chaque GET avec
`If-None-Match`. CORS autorise par défaut localhost sur les ports 5173 et 3000 ;
`REGISTRY_ORIGINS` accepte une liste d’origines séparées par des virgules.
CORS ne remplace pas une authentification. Ce projet pédagogique ne gère pas les droits d’accès.

### Bonus — GraphQL

```powershell
python scripts/graphql_client.py watch
# Dans un autre terminal :
python scripts/graphql_client.py publish
python scripts/graphql_client.py query
```

`publish` crée un utilisateur et un modèle. `watch` écoute les publications par SSE
(POST /graphql avec Accept: text/event-stream) ; relancer le client si le flux expire.
La requête suivante évite de charger les liens et les dates des modèles puis de
contacter chaque propriétaire pour connaître son organisation :

```graphql
{ models(framework: "pytorch") { content { name owner { organization } } } }
```

### Swagger Codegen

La sortie [Python/Flask](generated/flask/) est un squelette généré, pas un
second serveur métier. Spring Boot reste le serveur déployé. Pour régénérer :

```powershell
New-Item -ItemType Directory -Force target | Out-Null
curl.exe -fsSL https://repo.maven.apache.org/maven2/io/swagger/codegen/v3/swagger-codegen-cli/3.0.86/swagger-codegen-cli-3.0.86.jar -o target/codegen.jar
java -jar target/codegen.jar generate -l python-flask -i src/main/resources/static/openapi.yaml -o generated/flask
python -m compileall -q generated/flask
```

Le [compte rendu du devoir 3](output/pdf/REST_API_V2_ELJAHIDI_ELMEHDAOUI.pdf)
présente les choix techniques, les captures d’écran et les vérifications locales.

<a id="devoir-4"></a>
## Devoir 4 — Optimisation et DevSecOps

Activer le hook dans chaque nouveau clone (Python 3.9+, Git, Windows ou Linux x64) :

```powershell
git config --local core.hooksPath .githooks
git hook run pre-commit
python ci/test_gate.py -v
```

Le hook vérifie les espaces et les secrets dans les changements indexés. Le premier
lancement installe Gitleaks dans le répertoire Git après vérification de son empreinte.
Le pipeline vérifie aussi les commits intermédiaires, même si le hook n’a pas été installé.

Le [workflow réutilisable](.github/workflows/verify.yml) teste le JAR et produit
les rapports Semgrep, CycloneDX/Trivy, image Docker et contrôles HTTP isolés.
Un score CVSS strictement supérieur à 5, une sévérité HIGH, CRITICAL ou ERROR,
un contrôle HTTP en échec ou un rapport incomplet bloquent la publication.

- [Guide DevSecOps](docs/devsecops.md) : règles, runner, reproduction, alertes et DefectDojo.
- [Compte rendu du devoir 4](output/pdf/DEVSECOPS_ELJAHIDI_ELMEHDAOUI.pdf).
