# Git tools

[![en](https://img.shields.io/badge/lang-en-blue.svg)](/README.md)

## Qu'est-ce que c'est ?

Ceci est une collection d'outils pour aider les utilisateurs à travailler avec des fichiers binaires dans git.
Cette collection comprend :

- Un outil empêchant l'utilisateur de commit un fichier plus lourd que 20 Go.
- Un outil empêchant l'utilisateur de commit un fichier verrouillé par un autre utilisateur sur la même branche.
- Un outil de fusion pour les fichiers **".tox"** lors d'un conflit. (TouchDesigner).
- Un outil pour vérifier la différence entre 2 fichiers **".uasset"** lors d'un conflit. (Unreal Engine)

## Installation

Les outils peuvent être téléchargés depuis ce dépôt en utilisant **npx**. Vous pouvez utiliser la commande `npx github:collegebdeb/git-tools` pour sélectionner les outils à installer. Par défaut, yous les outils seront sélectionnés.

**Terminal**

```
npx github:collegebdeb/git-tools
```

Les outils pour les fichiers volumineux et les fichiers verrouillés sont des scripts `pre-commit` qui s'exécutent en utilisant **[Husky](https://typicode.github.io/husky/)**. Si un ou plusieurs de ces scripts sont sélectionnés, **Husky** sera automatiquement ajouté au projet. Si le projet n'utilise pas déjà **node_modules**, `node_modules/` sera automatiquement ajouté au fichier `.gitignore` du projet.

L'outil de fusion pour les fichiers **".tox"** et l'outil de différence pour les fichiers **".uasset"** sont automatiquement configurés lors de l'installation pour s'ouvrir lorsque la commande `git mergetool` est lancée pendant un conflit.

Les outils sont configurés localement sur le dépôt git. Si un projet utilisant ces outils est cloné, les outils doivent être réinitialisés. Les outils pour les fichiers volumineux et les fichiers verrouillés peuvent être réinitialisés en utilisant la commande `npm install` _(la même commande que pour Husky)_. L'outil de fusion et l'outil de différence peuvent être réinitialisés en utilisant les commandes `npm run toxdiff` et `npm run uassetdiff` respectivement.

> **Note** : Depuis la version 12 de npm, vous devez explicitement autoriser npm à télécharger les packages à partir de GitHub. Cela peut être fait en ajoutant le flag `--allow-git=all` à la commande npx dans votre terminal ou en ajoutant un fichier **".npmrc"** à la racine de votre projet.

**.npmrc**

```
allow-git=all
```

## Comment ça marche ?

### Vérificateur de fichiers volumineux

- Un fichier JavaScript qui vérifie la taille de chaque fichier indexé avant chaque commit.
- Si un ou plusieurs fichiers en cours de validation sont plus grands que 20 Go, un message d'erreur invitant l'utilisateur à réduire la taille du fichier sera affiché.

### Vérificateur de fichiers verrouillés

- Un fichier JavaScript qui vérifie chaque fichier indexé pour voir s'ils ont été verrouillés par un autre contributeur avant chaque commit.
- Si un ou plusieurs fichiers en cours de validation sont verrouillés, un message d'erreur indiquant à l'utilisateur que le fichier ne peut pas être validé sera affiché.

### Outil de différence de fichiers uasset

- Un script Python qui lance l'outil Diff intégré d'Unreal Engine en utilisant la version actuelle du fichier et la version distante de git.
- Comme l'outil Diff d'Unreal Engine ne permet pas à l'utilisateur de sélectionner la version du fichier à conserver, une petite fenêtre permettant à l'utilisateur de sélectionner la version à conserver s'ouvrira également.
- L'outil Diff s'ouvrira en utilisant la version actuelle du uproject.

### Outil de fusion de fichiers tox

- Un script Python qui lance un projet TouchDesigner contenant 2 volets, chacun contenant respectivement la version actuelle et la version distante du fichier.
- Avec cet outil, il est possible de faire des modifications aux opérateurs avant d'en choisir un. Les deux fichiers peuvent être sélectionnés et modifiés.
- Lors d'un enregistrement, une fenêtre demandera à l'utilisateur de sélectionner la version à conserver.
- Si l'opérateur contient un lien relatif vers un fichier externe (image, son, texte, etc), le champ de texte "Set Root Folder" en bas du volet de gauche peut être utilisé pour identifier la racine de laquelle le lien devrait être observé.

## Prérequis

- Node.js
- Python
- TouchDesigner ^2025 (pour l'outil de fusion)
- Unreal Engine ^5 (pour l'outil de différence)

## Testé sur

Windows 11
