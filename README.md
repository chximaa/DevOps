# Devoir 3 — Registre de modèles ML

Java 25, Spring Boot 4.2 et H2. Depuis la racine du dépôt, sous PowerShell :

```powershell
.\mvnw.cmd -B package
java -jar target/demo-0.0.1-SNAPSHOT.jar
```

Sous Linux, utiliser `./mvnw -B package`. Par défaut, les données sont dans
`./data/registry`. Pour une démonstration isolée, ajouter
`--spring.datasource.url=jdbc:h2:mem:demo` à la commande Java.

- [Application Vue](http://localhost:8080/) : recherche, tri, filtre et navigation.
- [Swagger UI](http://localhost:8080/swagger-ui.html) : 11 opérations REST.
  [Contrat OpenAPI](src/main/resources/static/openapi.yaml).
- [GraphiQL](http://localhost:8080/graphiql) et [schéma GraphQL](src/main/resources/graphql/schema.graphqls).

## Démonstration HTTP

Dans un second terminal, avec Python 3.9+ (bibliothèque standard) :

```powershell
python scripts/demo.py --keep
Start-Process target/journal.html
```

Le script crée un utilisateur et cinq modèles. Sans `--keep`, il vérifie aussi les suppressions
et retire ses propres données. Pour un autre port, ajouter `--url http://localhost:8093`.
Le journal local affiche une sélection des champs et permet de déplier chaque corps complet.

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

## GraphQL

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

## Swagger Codegen

La sortie [Python/Flask](generated/flask/) est un squelette généré, pas un
second serveur métier. Spring Boot reste le serveur déployé. Pour régénérer :

```powershell
New-Item -ItemType Directory -Force target | Out-Null
curl.exe -fsSL https://repo.maven.apache.org/maven2/io/swagger/codegen/v3/swagger-codegen-cli/3.0.86/swagger-codegen-cli-3.0.86.jar -o target/codegen.jar
java -jar target/codegen.jar generate -l python-flask -i src/main/resources/static/openapi.yaml -o generated/flask
python -m compileall -q generated/flask
```

## CI/CD

Le [workflow du devoir 2](.github/workflows/ci-cd.yml) construit et teste le JAR, publie
l’image GHCR puis déploie sur le runner Windows. Le test de disponibilité contrôle
`/users` et `/v2/models`. Le déploiement nécessite Docker et le runner actifs.
Le [compte rendu](output/pdf/REST_API_V2_ELJAHIDI_ELMEHDAOUI.pdf) présente les vérifications locales.
