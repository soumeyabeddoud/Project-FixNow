# Démarrage local de FixNow

## Pré-requis

- Python 3.13
- MySQL démarré localement sur `127.0.0.1:3306`
- La base existante `fixnow_db`

## Environnement Python

Depuis la racine du projet, dans PowerShell :

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python --version
python -m pip check
```

Si PowerShell bloque l’activation, utilisez directement l’interpréteur du projet :

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

VS Code est configuré pour utiliser `.venv\Scripts\python.exe`. Ouvrez la racine du projet dans VS Code, puis créez un nouveau terminal intégré afin que l’environnement soit activé.

## Configuration locale

Le fichier `.env` local est ignoré par Git et ne doit pas être partagé. Il contient les paramètres utilisés par Django. S’il n’existe pas lors d’une nouvelle installation, copiez le modèle puis modifiez `.env` localement :

```powershell
Copy-Item .env.example .env
```

Vérifiez dans `.env` les paramètres `DB_ENGINE=mysql`, `DB_NAME=fixnow_db`, `DB_USER`, `DB_PASSWORD`, `DB_HOST=127.0.0.1` et `DB_PORT=3306`. Saisissez votre mot de passe MySQL uniquement dans ce fichier local ; ne le collez pas dans le terminal, le code ou Git. Ne remplacez pas un `.env` déjà configuré.

## Démarrer MySQL

Dans Windows, ouvrez **Services** (`services.msc`) et démarrez le service MySQL installé (souvent nommé `MySQL80`). Vous pouvez rechercher son nom dans PowerShell avec :

```powershell
Get-Service *MySQL*
```

La commande `Start-Service <NomDuService>` nécessite un PowerShell lancé avec les droits appropriés.

## Vérifications et serveur Django

Depuis la racine du projet, avec l’environnement activé :

```powershell
python manage.py check
python manage.py runserver
```

Le serveur local est accessible à `http://127.0.0.1:8000/`. La documentation interactive est disponible à `http://127.0.0.1:8000/api/docs/`.

**Important — migrations :** la migration `accounts.0003` du dépôt ne correspond pas à celle enregistrée comme appliquée dans la base existante. La migration locale supprimerait la colonne `phone`, qui contient des données. N’exécutez pas `migrate`, `makemigrations`, `--fake` ou `--fake-initial` sur cette base tant que l’historique n’a pas été réconcilié et que la solution n’a pas été approuvée.

**Résolution proposée, sans changement appliqué :**

1. Rechercher la migration exacte `accounts.0003_remove_worker_role` dans la source de déploiement ou une sauvegarde versionnée faisant autorité.
2. Comparer cette migration, le graphe local et le schéma MySQL réel avant de définir une réconciliation qui conserve `phone` et toutes les données.
3. Si la migration d’origine est introuvable, ne pas deviner ni falsifier l’historique : soumettre une stratégie de migration additive et non destructive pour approbation avant toute modification des migrations ou de la base.

## Tester l’API avec Postman

1. Utilisez `http://127.0.0.1:8000` comme URL de base.
2. Pour vous connecter, envoyez une requête `POST` à `/api/accounts/login/` avec les identifiants d’un compte existant. La réponse fournit les jetons JWT.
3. Dans Postman, choisissez **Authorization > Bearer Token** et renseignez le jeton d’accès pour les routes protégées.
4. Les routes de compte sont sous `/api/accounts/`, les rapports sous `/api/reports/`, le workflow sous `/api/workflow/` et les affectations sous `/api/assignments/`.
5. Pour découvrir le schéma et les opérations disponibles, consultez `/api/docs/`.
