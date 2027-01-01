# Devoir 4 — Exploiter le pipeline

## Événements et séparation des droits

Le [workflow principal](../.github/workflows/ci-cd.yml) appelle le
[workflow de vérification](../.github/workflows/verify.yml). L’analyse s’exécute
sur un runner Ubuntu hébergé par GitHub, avec lecture seule du dépôt.

| Événement | Vérifications | Publication / déploiement |
| --- | --- | --- |
| Push sur main ou PR vers main, documentation seule | Hygiène des commits | Non |
| PR modifiant du code, une dépendance ou la CI | Hygiène, tests, image et analyses | Non |
| Push applicatif sur main | Mêmes vérifications | Seulement si elles réussissent |
| Lundi 05:15 UTC ou lancement manuel | Vérification complète, même sans changement | Non |

Le cas documentaire est limité au README, aux Markdown de docs et aux PDF de
output/pdf. La comparaison des arbres sert seulement à choisir les jobs :
l’hygiène contrôle chaque commit entrant. Une nouvelle PR remplace la validation
précédente de la même PR. Dans les règles de branche, rendre le contrôle d’hygiène
obligatoire et soumettre les modifications des workflows à revue. Un workflow ne
peut pas à lui seul empêcher un push déjà accepté par GitHub.

## Hooks et tests

Depuis la racine du clone, avec Git et Python 3.9+ :

```powershell
git config --local core.hooksPath .githooks
git hook run pre-commit
python ci/hygiene.py --base HEAD~1 --head HEAD
python ci/test_gate.py -v
```

Le [hook](../.githooks/pre-commit) appelle le [même programme](../ci/hygiene.py)
que le job hygiene. La première exécution télécharge Gitleaks 8.30.1 pour Windows
ou Linux x64 et compare son archive au SHA-256 attendu. Les valeurs détectées
sont masquées. Un échec d’installation ou de contrôle bloque la suite.
Vérifier les espaces avec `git diff --cached --check`. En cas de secret publié,
le révoquer et le remplacer avant de traiter l’historique. Supprimer la valeur
dans un commit ultérieur ne rend pas le premier commit conforme.

## Cache et mesures

Le cache de setup-java dépend du système et du contenu du POM. Pour reproduire la
comparaison, choisir **Actions → CI/CD → Run workflow → benchmark**, ou exécuter
`python ci/benchmark.py`. Le script copie uniquement le projet Maven dans un
dossier temporaire et lance deux fois `clean package` avec le même dépôt Maven
initialement vide. Le cache personnel n’est pas supprimé. Le wrapper et les caches
du système ne sont pas purgés. Les durées ne prédisent pas celles de GitHub Actions.

## Reproduire les contrôles de sécurité

JDK 25, Python 3.9+ et Docker en mode conteneurs Linux. Voici les commandes
Bash depuis la racine. Conserver les rapports d’une même exécution ensemble.
La première récupération des bases Trivy peut prendre plusieurs minutes.

```bash
set -eu
./mvnw -B -ntp package
./mvnw -B -ntp org.cyclonedx:cyclonedx-maven-plugin:2.9.1:makeBom -DoutputFormat=json
mkdir -p target/security
docker build --pull --target ci -t registry-candidate:ci .
docker image save -o target/candidate.tar registry-candidate:ci
docker run --rm --network none -v "$PWD:/src:ro" semgrep/semgrep:1.190.0 \
  semgrep scan --metrics=off --disable-version-check --strict --config ci/semgrep.yml \
  --json src/main/java scripts ci > target/security/sast.json
docker run --rm -v registry-db:/root/.cache/trivy -v "$PWD/target/bom.json:/bom.json:ro" \
  aquasec/trivy:0.77.0 sbom --timeout 12m --no-progress --list-all-pkgs \
  --format json /bom.json > target/security/sca.json
docker run --rm -v registry-db:/root/.cache/trivy -v "$PWD/target/candidate.tar:/candidate.tar:ro" \
  aquasec/trivy:0.77.0 image --timeout 15m --no-progress --list-all-pkgs --scanners vuln \
  --image-config-scanners misconfig --format json --input /candidate.tar > target/security/container.json
python3 ci/probe.py registry-candidate:ci
python3 ci/gate.py
```

Le contrôle dynamique lance une API jetable, en réseau isolé, avec H2 en mémoire.
Un deuxième conteneur Python partage uniquement son espace réseau. Il contrôle
les en-têtes, les origines, la pagination, les formats et la version, sans port
publié. Ces tests négatifs ciblés ne constituent pas un audit d’intrusion.

## Runner Windows et déploiement

Dans **Settings → Actions → Runners**, utiliser le runner de confiance
`windows-runner` avec les étiquettes `self-hosted`, `Windows` et `X64`.
Pour une nouvelle machine dédiée, suivre la procédure d’enregistrement Windows x64
affichée par GitHub, sans copier le jeton dans Git. Docker Desktop doit utiliser
les conteneurs Linux. Vérifier que le compte du runner dispose de Python, Git,
PowerShell, Docker Compose et de l’accès au moteur.

```powershell
docker info --format '{{.OSType}}'
python --version
Set-Location C:\actions-runner
.\run.cmd
```

Sous Windows, le job orchestre les deux conteneurs avec Docker plutôt que
d’utiliser la clé GitHub `container:` d’un runner Linux. Il ne reçoit aucune PR
dans ce workflow. Pour un dépôt public, préférer une machine dédiée sans secrets
personnels et exiger une revue des workflows des contributeurs externes.
Le job package publie l’archive validée, sans reconstruire l’image. Le job deploy
récupère le tag SHA, vérifie le candidat puis appelle Compose. En cas d’échec
après démarrage, redéployer le dernier SHA validé après contrôle de la compatibilité
de la base. Le retour arrière n’est pas automatique.

## Décision et traitement des risques

Le [contrôle de publication](../ci/gate.py) retient le score CVSS maximal publié
par les sources disponibles. Il bloque au-dessus de 5,0 ou dès HIGH, CRITICAL ou
ERROR, même sans score. Une erreur de scan, un contrôle HTTP en échec ou un
rapport manquant empêche également la publication. Les totaux comptent les
occurrences, pas des CVE uniques.

| Priorité | Traitement proposé |
| --- | --- |
| Critique ou secret exposé | Suspendre la diffusion, révoquer le secret si nécessaire, attribuer la correction le jour même. |
| Autre résultat bloquant | Examiner la portée et la version corrigée, corriger avant publication et relancer les quatre contrôles. |
| Résultat non bloquant | Ouvrir une fiche avec responsable, exposition, preuve et date de revue sous 30 jours. |

Une acceptation temporaire concerne uniquement un résultat non bloquant. Documenter
la justification, la mesure compensatoire et l’échéance. Le binôme revoit la fiche
et la ferme après une nouvelle vérification. Aucune liste d’exclusion générale.

## Centralisation et alertes

La synthèse Actions et l’artefact `security-<run_id>-<tentative>` contiennent
respectivement le bilan et les preuves (14 jours). Le dépôt étant public, ne
jamais déposer de clés, d’en-têtes d’authentification ou de corps sensibles.

- **DefectDojo** : renseigner la variable Actions `DEFECTDOJO_URL` en HTTPS
  et le secret `DEFECTDOJO_API_TOKEN` d’un compte autorisé à importer. Le job
  `centralize` utilise l’[action officielle](https://docs.defectdojo.com/import_data/import_scan_files/github_actions/)
  pour réimporter les quatre rapports dans des tests distincts : Semgrep JSON
  Report, deux Trivy Scan et SARIF pour les contrôles HTTP. Un échec de la porte
  n’empêche pas la collecte. La fermeture automatique des alertes est désactivée.
- **Slack** : ajouter un webhook entrant dans le secret Actions `SLACK_WEBHOOK_URL`.
  Sur main hors PR, le job notify transmet le nombre de blocages, le SHA et le
  lien du run. Sans webhook, les annotations et les notifications d’échec Actions
  restent disponibles selon les préférences GitHub. Pour les PR, consulter le
  résumé du contrôle : aucun secret d’intégration n’est transmis.

Les intégrations externes restent inactives tant que leurs paramètres ne sont pas
renseignés. Leur configuration n’est pas nécessaire à la décision locale.
