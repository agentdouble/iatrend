---
name: veille-ia-dev
description: Rechercher, vérifier, rédiger et versionner une newsletter française sur les meilleures actualités, astuces, outils et idées concernant le développement avec l’IA. Utiliser pour une veille IA/dev ponctuelle ou récurrente ; ne pas utiliser pour une simple liste de liens sans synthèse éditoriale.
---

# Veille IA Dev

Produire une véritable newsletter utile aux développeurs, fondée sur des sources
récentes et vérifiables. Raconter les évolutions et leurs conséquences concrètes ;
ne jamais livrer un agrégat de titres ou d’extraits RSS.

## Recherche

1. Déterminer la date de l’édition dans le fuseau `Europe/Paris`.
2. Examiner en priorité les dernières 24 heures. Étendre jusqu’à 72 heures si
   l’actualité est trop faible, en indiquant clairement les dates.
3. Lire [references/sources.md](references/sources.md) pour couvrir les différentes
   familles de sources. Utiliser le Web et, lorsqu’une session utilisable est
   disponible, le navigateur pour X. Ne jamais contourner une restriction de site.
4. Ouvrir les pages retenues. Vérifier le titre, la date, l’auteur ou l’éditeur et
   le lien original. Pour une annonce produit, préférer la documentation, le
   changelog ou le dépôt officiel au commentaire qui l’a signalée.
5. Dédupliquer les annonces relayées sur plusieurs plateformes et conserver les
   relais communautaires uniquement lorsqu’ils ajoutent un retour d’expérience.

Ne pas forcer un quota par source. Rechercher néanmoins dans plusieurs familles :
annonces officielles, dépôts/projets, communautés et retours de praticiens. Signaler
explicitement lorsqu’une source attendue, notamment X, n’a pas pu être consultée.

## Sélection et rédaction

Lire [references/ligne-editoriale.md](references/ligne-editoriale.md) avant de
rédiger. Sélectionner les éléments selon leur nouveauté, leur utilité concrète,
leur crédibilité et leur potentiel d’expérimentation.

Chaque sujet principal doit expliquer :

- ce qui s’est réellement passé ;
- pourquoi cela compte pour un développeur ;
- ce qu’il peut essayer ou surveiller ;
- ce qui relève du fait, du retour communautaire ou de l’analyse éditoriale ;
- où vérifier l’information, avec un lien direct vers la source.

Ne jamais inventer un test, un chiffre, une citation ou une capacité absente des
sources. Employer un langage prudent pour les projets peu validés et les signaux
communautaires.

## Livrable

Écrire l’édition dans :

```text
editions/YYYY/MM/YYYY-MM-DD.md
```

Inclure un frontmatter avec `title`, `date`, `generated_at`, `edition` et
`status: draft`. Une édition normale comprend une introduction, « L’essentiel du
jour », des trouvailles rapides, une idée à construire, un signal faible et une
section méthode/limites. Adapter la longueur à la qualité réelle des informations.

Relire le fichier avant de le versionner : liens présents, dates cohérentes,
absence de doublons, narration suffisante et séparation nette entre faits et
interprétation.

## Versionnement Git

Effectuer les opérations Git seulement lorsque la demande ou l’automation les
autorise explicitement.

- Partir de la branche principale à jour.
- Utiliser `veille/YYYY-MM-DD` pour la branche quotidienne.
- Mettre à jour la même branche lors d’une relance le même jour.
- Créer un commit `veille: édition du YYYY-MM-DD`.
- Pousser la branche et créer ou actualiser une pull request vers `main`.
- Ne jamais fusionner automatiquement la pull request.
- Ne pas modifier les éditions antérieures sans le signaler dans leur frontmatter.

À la fin, fournir le chemin de l’édition, le nombre de sujets retenus, les sources
indisponibles et le lien de la pull request lorsque celle-ci a été créée.
