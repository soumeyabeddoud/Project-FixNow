# FixNow – Frontend (React + Vite)

## Lancer le projet
1. Backend : `python manage.py migrate` puis `python manage.py runserver` (port 8000)
2. Frontend :
       npm install
       npm run dev
   Ouvrir http://localhost:5173

Autre adresse d'API : copier `.env.example` vers `.env` et modifier `VITE_API_URL`.

## Comptes
- Étudiant : bouton "Get started" (inscription).
- Premier Admin 1 : `python manage.py createsuperuser`, puis dans /admin/ mettre role = Admin 1.
  (createsuperuser crée par défaut un rôle STUDENT.)
- Techniciens et autres admins : menu "Staff accounts" de l'Admin 1.

La connexion se fait avec le **username**, pas l'email.

## Structure
    src/
      api/         appels vers Django (une fonction par endpoint)
      context/     authentification (JWT)
      components/  Header, Sidebar, Footer, Layout, tableaux
      pages/       auth/ student/ admin/ technician/ common/
      styles/      global.css

## Non inclus (absent du backend)
Notifications, contact support, mot de passe oublié, déconnexion côté serveur.
`PATCH /workflow/reports/{id}/status/` n'est pas appelé : les endpoints Admin 1 et
technicien font les mêmes changements.
