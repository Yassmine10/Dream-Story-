# Dream Story by Yosra

Boutique de mode pudique en français, réalisée avec Django et React. Le catalogue est chargé depuis Django. Les prix sont en dinars tunisiens (TND).

## Démarrage local

Prérequis : Python 3.10 ou supérieur, Node.js 20.19+ ou 22.12+ et npm.

Dans un premier terminal PowerShell

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate

.\.venv\Scripts\python.exe manage.py createsuperuser
.\.venv\Scripts\python.exe manage.py runserver
```

Dans un second terminal, depuis la racine du projet

```powershell
cd frontend
npm install
npm run dev
```

Ouvrir http://localhost:5173. Le studio d’administration Dream Story est accessible à http://127.0.0.1:8000/admin/ avec le compte superutilisateur créé ci-dessus. La console Django standard est disponible à http://127.0.0.1:8000/django-admin/.

## Fonctionnalités

- Mise en page responsive inspirée des références, avec le logo fourni.
- Collections, filtres, recherche et fiches produits.
- Favoris et panier conservés dans le navigateur.
- Commande enregistrée dans SQLite avec coordonnées et total calculé par Django.
- Gestion des produits et consultation des commandes dans l’administration.

## Vérifications

Depuis backend, lancer `python manage.py test`. Depuis frontend, lancer `npm run build`.

## Publication

Le déploiement gratuit est préparé pour GitHub Pages (React) et Render (Django), avec Neon pour PostgreSQL et Cloudinary pour les photos. Le workflow `.github/workflows/pages.yml` construit le site sous `/Dream-Story-/`. Le Blueprint `render.yaml` utilise Render Free. Sur une base vide, `seed_catalog` importe le catalogue de départ et ses photos, sans importer de commandes ni de comptes locaux.

Pour publier :

1. Créer un projet gratuit Neon et un compte Cloudinary gratuit. Dans Render, créer le Blueprint depuis ce dépôt puis fournir les variables secrètes `DATABASE_URL` (URL Neon), `CLOUDINARY_URL` (URL API Cloudinary), `DJANGO_SUPERUSER_USERNAME` et `DJANGO_SUPERUSER_PASSWORD`. Choisir un mot de passe unique d’au moins 12 caractères. Ne pas enregistrer ces valeurs dans Git.
2. Après le premier déploiement Render, copier l’adresse de l’API et la renseigner comme variable GitHub `VITE_API_BASE_URL` dans Settings → Secrets and variables → Actions → Variables.
3. Dans Settings → Pages, choisir GitHub Actions comme source. Lancer une première fois « Deploy boutique to GitHub Pages » depuis l’onglet Actions; les pushes suivants sur `main` publieront automatiquement le site.

La boutique est accessible à `https://yassmine10.github.io/Dream-Story-/` et l’administration à `/admin/` sur l’adresse Render. Les commandes sont enregistrées dans PostgreSQL Neon et consultables dans l’administration. Les offres gratuites ont des quotas et Render endort le serveur après inactivité; son réveil peut prendre environ une minute. Le site ne prend pas de paiement en ligne et n’envoie pas encore d’e-mail de notification.

## Suivi des commandes

Chaque commande envoyée depuis le formulaire est enregistrée dans la base SQLite persistante `backend/db.sqlite3`, avec ses articles, quantités, prix et coordonnées. Le tableau de bord Django affiche les nouvelles commandes et se rafraîchit toutes les 30 secondes. Ouvrir une commande permet de modifier son statut. La liste des commandes permet également de modifier les statuts.

Le suivi se fait dans l’administration. Aucun e-mail de notification n’est envoyé. Pour recevoir des commandes depuis des clients sur Internet, il faut héberger la boutique et sa base sur un serveur accessible et persistant.


## Catalogue dynamique

Dans l’administration Django, créer une catégorie, puis ajouter un produit en choisissant sa catégorie et en téléversant sa photo. Le nom, le prix, la description, la photo et l’état actif sont enregistrés dans la base. Seuls les produits actifs sont affichés dans React. Les cartes de collection utilisent la première photo disponible de leur catégorie.

Les anciens produits présents dans la base ont été conservés. Pour les masquer, décocher « active » dans l’administration. Les images téléversées sont conservées dans `backend/media/`. Lors d’un déploiement, prévoir un stockage persistant pour ce dossier.


Les nouvelles pages d’administration sont accessibles via `/admin/` après connexion avec le compte staff. Elles permettent de créer, modifier, filtrer et supprimer les produits et catégories, ainsi que consulter les commandes et changer leur statut. Les images de produits se téléversent depuis le formulaire produit.

## Administration Dream Story

Ouvrez `http://127.0.0.1:8000/admin/` et connectez-vous avec le compte superutilisateur. Le tableau de bord permet de gérer produits et collections avec recherche, filtres, ajout, modification, suppression et téléversement de photos. La section commandes affiche le client, les articles, les totaux et le statut modifiable. La console Django standard reste à `/django-admin/`.

Tous les prix sont enregistrés et affichés en TND avec trois décimales. Les anciens montants en euros ont été convertis en dinars avec le taux de référence publié pour le 23 décembre 2026 (1 EUR = 3,3135 TND), puis arrondis au millime. La boutique et le tableau de bord utilisent la même base de données.

Les collections acceptent maintenant une photo envoyée depuis l’appareil dans le formulaire « Ajouter une collection » ou « Modifier la collection ». Cette image s’affiche sur la boutique. Les photos téléversées sont enregistrées dans `backend/media/collections/`. Les photos produits sont aussi servies depuis `backend/media/products/`.

Chaque fiche produit accepte une liste de couleurs et une liste de tailles séparées par des virgules dans l’administration. Le client choisit ses options avant d’ajouter l’article au panier. Les choix sont enregistrés sur la ligne de commande et visibles dans son détail. Les produits existants gardent leur couleur actuelle, et leurs tailles doivent être renseignées dans l’administration.

Le formulaire de commande demande maintenant un téléphone et l’enregistre avec le nom, l’e-mail, l’adresse et les articles. Le numéro est visible dans la liste et la fiche de commande de l’administration. Les commandes sont envoyées à l’API Django avec validation CSRF configurée pour le serveur React local.

Sur la fiche produit, le bouton d’ouverture affiche une galerie plein écran. Dans l’édition du produit, « Galerie du produit » permet d’ajouter plusieurs photos et d’indiquer la couleur associée à chacune. Si le client choisit une couleur, seules les photos associées à cette couleur sont proposées dans la galerie. Une image sans couleur sert de photo commune.

Les sélecteurs de tailles reprennent le modèle fourni : tailles en stock sélectionnables, tailles en rupture grisées et barrées avec une cloche. Dans l’administration, renseignez « Tailles disponibles » et « Tailles indisponibles ». Pour définir une couleur précise, utilisez le format `Noir|#171717`.

Sur la fiche produit, l’ouverture affiche une galerie plein écran. Dans l’édition du produit, « Galerie du produit » permet d’ajouter plusieurs photos et d’indiquer la couleur associée à chacune. Quand le client choisit une couleur, la galerie affiche les photos associées. Une image sans couleur sert de photo commune.

Les frais de livraison se règlent dans « Administration > Livraison » (`/admin/studio/delivery/`). Le montant configuré en TND apparaît dans le panier et le récapitulatif de commande. Django recalcule le total au moment de l’enregistrement et conserve les frais appliqués sur chaque commande.
