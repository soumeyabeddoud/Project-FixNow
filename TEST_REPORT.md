# FixNow — Rapport QA (`TEST_REPORT.md`)

Date : 2026-12-03  
Périmètre : Backend Django REST (`FixNow/`) et Front-end React + Vite (`fixnow-frontend/`)

---

## 1. Sauvegarde et environnement
- **Sauvegarde préalable** : copie complète du code (`FixNow/` et `fixnow-frontend/`) et export JSON de la base MySQL (`fixnow_db_backup.json`) enregistrés dans `_backup_qa/` (hors `.venv`, `node_modules`, `.git`, `media`).
- **Base de tests** : tous les tests QA automatisés ont été exécutés sur une base SQLite en mémoire séparée (`DB_ENGINE=sqlite`, `DB_NAME=:memory:`), sans modifier ni supprimer la base MySQL `fixnow_db`.

---

## 2. Vérifications système et build

| Vérification | Résultat | Détails |
| --- | --- | --- |
| `python manage.py check` | **OK** | `System check identified no issues (0 silenced).` |
| `python manage.py makemigrations --check --dry-run` | **OK** | `No changes detected` |
| `python manage.py test -v 2` (SQLite) | **OK** | **31/31 tests passés** en 230.308s |
| `npm install` (`fixnow-frontend`) | **OK** | 63 paquets installés |
| `npm run build` (`vite build`) | **OK** | 61 modules compilés en 2.11s (`dist/` généré) |
| Proxy Vite `/api/` -> Django `127.0.0.1:8000` | **OK** | `GET http://localhost:5173/api/` -> `200 OK` |
| Connexion MySQL (lecture seule) | **OK** | `('fixnow_db', '8.0.41')` |

---

## 3. État par fonctionnalité (exécuté réellement)

### Authentification & Comptes (`accounts`)
- `GET /api/`, `GET /api/accounts/` : **OK**
- `POST /api/accounts/register/` (création étudiant, champs manquants `400`, rôle admin ignoré) : **OK** *(corrigé)*
- `POST /api/accounts/login/`, `POST /api/accounts/refresh/` (JWT valide, mauvais identifiants `401`) : **OK**
- `GET / PATCH /api/accounts/profile/` (avec `phone`, sans token `401`, token expiré `401`) : **OK** *(corrigé)*
- `POST /api/accounts/password/change/` (nouveaux tokens émis, ancien mot de passe rejeté) : **OK**
- `POST /api/accounts/admin/create/` (`ADMIN_1` uniquement, `STUDENT`/`ADMIN_2` -> `403`, rôle `WORKER` rejeté -> `400`, spécialité requise pour `ADMIN_2`) : **OK**
- Rôle hérité `WORKER` en base : bloqué en `403` sur toutes les routes protégées (`reports`, `dashboards`, `assignments`, `workflow`) : **OK**

### Signalements (`reports`)
- `GET / POST /api/reports/` (création étudiant avec photo PNG, fichier non-image -> `400`, photo > 10 Mo -> `400`, champs manquants -> `400`, accès rôle non étudiant -> `403`) : **OK** *(corrigé)*
- `GET / PATCH / DELETE /api/reports/<id>/` (isolation par propriétaire/rôle `403`, champs protégés `400`, suppression uniquement si `Submitted`, ID inexistant -> `404`) : **OK**
- `POST /api/reports/<id>/additional-info/` (réponse étudiant après `Needs More Info` -> `Verified`, ID inexistant -> `404`) : **OK**
- Filtres (`status`, `category`, `priority`, `created_after`, `created_before`), `search`, pagination (`page=1/2`, 20 éléments/page), filtres invalides (`400`) : **OK**
- Dashboards (`/api/student/dashboard/`, `/api/admin1/dashboard/`, `/api/admin2/dashboard/` + contrôle de rôle `403`) : **OK**

### Assignations & Workflow (`assignments`, `workflow`)
- Scénario (a) complet : inscription -> signalement avec photo -> `verify` -> `priority` (`URGENT`) -> `assign` -> `ACCEPTED` -> `IN_PROGRESS` -> `RESOLVED` -> `confirm-resolution` (`Resolved`) : **OK**
- Scénario (b) : `verify` -> `request-info` (`Needs More Info`) -> réponse étudiant (`Verified`) : **OK**
- Scénario (c) : `reject` (motif obligatoire `400` si vide) : **OK**
- Scénario (d) : technicien qui refuse (`DECLINED`, motif obligatoire, retour à `Verified` et réassignation) : **OK**
- Scénario (e) : tâche bloquée (`BLOCKED`, motif obligatoire) puis reprise (`IN_PROGRESS`) et résolution : **OK**
- Scénario (f) : planification (`schedule`), correspondance de spécialité (`water` -> `PLUMBER`, `electricity` -> `ELECTRICIAN`, `carpentry` -> `CARPENTER`), historique (`/api/workflow/reports/<id>/history/`, `/api/assignments/admin1/reports/<id>/history/`, `/api/assignments/admin2/assignments/<id>/history/`), synchronisation `PATCH /api/workflow/reports/<id>/status/` : **OK**

### Front-end React (`fixnow-frontend`) & Navigation
- Pages publiques vérifiées dans le navigateur (`http://localhost:5173/`, `#/login`, `#/register`) et Swagger (`http://localhost:8000/api/docs/`) : **OK** (0 erreur console, 0 requête échouée).
- Scénarios interactifs dans le navigateur avec les 3 rôles (`STUDENT`, `ADMIN_1`, `ADMIN_2`) : **NON EXÉCUTÉ (quota atteint)** — l'agent navigateur a échoué avec `429 RESOURCE_EXHAUSTED` (voir section 5).

---

## 4. Erreurs trouvées et corrigées

1. **Hôte MySQL local (`FixNow/.env`)** : `DB_HOST=host.docker.internal` provoquait `Unknown server host` en local -> remplacé par `DB_HOST=127.0.0.1`.
2. **Désynchronisation schéma/migrations `accounts_customuser`** :
   - La base `fixnow_db` contenait `accounts.0003_remove_worker_role` avec les colonnes `phone` (`NOT NULL`, donnée existante `0550000000` pour `student1`) et `specialty` (`NOT NULL`), alors que le code local tentait `specialty=None` et supprimait `phone`.
   - **Correction** : conservation de `phone` (`default=""`) et `specialty` (`blank=True, default=""`) dans `accounts/models.py`, `accounts/serializers.py`, `accounts/admin.py` ; réconciliation via `accounts/migrations/0003_remove_worker_role.py` et `0004_alter_customuser_email_alter_customuser_phone.py`.
3. **Validation taille photo backend (`reports/serializers.py`)** : le front-end limitait les photos à 10 Mo mais pas le backend -> ajout de `validate_photo` (`MAX_PHOTO_BYTES = 10 * 1024 * 1024`) dans `FaultReportSerializer`.
4. **Catégorie Menuiserie (`carpentry`)** : ajout de `carpentry` dans `FaultReport.CATEGORY_CHOICES`, `assignments/services.py` (`"carpentry": "CARPENTER"`), `reports/migrations/0004_alter_faultreport_category.py` et `fixnow-frontend/src/constants.js`.
5. **Contexte de requête manquant (`assignments/views.py`)** : ajout de `context={"request": request}` aux appels `ReportForAdminSerializer` dans les vues d'action Admin 1 afin de retourner des URLs absolues pour `photo`.
6. **UI Délai de résolution & Téléphone (`fixnow-frontend`)** : ajout de `formatDuration` et affichage du délai d'ouverture / résolution dans `ReportDetail.jsx`, édition de `phone` dans `Profile.jsx`, création de `fixnow-frontend/.env`.
7. **Diagnostic `"Cannot reach the server. Is Django running on port 8000?"`** :
   - Deux processus Python écoutaient simultanément sur le port `8000` (`127.0.0.1:8000` et `0.0.0.0:8000`), et le front-end appelait directement `http://localhost:8000/api` (sujet aux résolutions IPv6 `::1` vs IPv4 `127.0.0.1` sous Windows).
   - **Correction** : arrêt du processus en double sur `0.0.0.0:8000`, ajout d'un proxy Vite (`/api` et `/media` -> `http://127.0.0.1:8000`) dans `fixnow-frontend/vite.config.js` et mise à jour de `fixnow-frontend/.env` (`VITE_API_URL=/api`). `http://localhost:5173/api/` répond désormais en `200 OK` sans dépendre du CORS en développement.
8. **Couverture de tests** : ajout de `workflow/tests.py`, `config/tests_qa.py` (incluant les tests sur le rôle `WORKER`), et tests complémentaires dans `accounts/tests.py` et `assignments/tests.py` (31 tests au total).

---

## 5. Ce qui n'a pas pu être testé
- **Parcours navigateur interactif complet sur les 3 rôles** : la base SQLite isolée (`_backup_qa/e2e_test.sqlite3`) et l'image PNG de test ont été préparées, mais le sous-agent navigateur a été bloqué par l'erreur API `429 RESOURCE_EXHAUSTED` avant d'exécuter les clics multi-rôles. Tous les flux correspondants ont toutefois été validés côté API dans `config/tests_qa.py`.
- **Avertissement mineur non bloquant** : `drf-spectacular` émet un avertissement `Priority1baEnum` lors de la génération du schéma `/api/schema/` (collision de nom d'enum `priority` entre `FaultReport` et `PrioritySerializer`).
