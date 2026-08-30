# iatrend

Newsletter quotidienne, sourcée et versionnée sur le développement avec l’IA.

Le dépôt est volontairement léger : Codex réalise la recherche, la vérification et
la rédaction avec le skill [`veille-ia-dev`](skill/veille-ia-dev/SKILL.md). Une
automation quotidienne lance ce travail à 08:00, heure de Paris, puis ouvre une
pull request contenant l’édition à relire.

## Organisation

```text
skill/veille-ia-dev/     Méthode de recherche et ligne éditoriale Codex
editions/YYYY/MM/        Newsletters quotidiennes au format Markdown
```

Le dépôt conserve ainsi le contenu publié et la méthode éditoriale, sans embarquer
de collecteur RSS, de dépendances Python ni de clé API dédiée.

## Exécution manuelle

Dans Codex :

```text
Utilise $veille-ia-dev pour produire la newsletter IA et développement du jour,
la versionner sur une branche quotidienne et ouvrir une pull request.
```

## Publication

Les éditions sont créées avec `status: draft`. Elles sont publiées sur une branche
`veille/YYYY-MM-DD` et doivent être relues puis fusionnées manuellement dans
`main`. L’automation ne fusionne jamais une pull request.
