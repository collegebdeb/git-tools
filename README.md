# Git tools

[![fr](https://img.shields.io/badge/lang-fre-blue.svg)](/lang/README.fr.md)

## What is this?

This is a collection of tools to help users work with binary files in git.
This collection includes :

- A tool preventing the user from committing a file larger than 20GB.
- A tool preventing the user from committing a file that was locked by another user on the same branch.
- A merge tool for **".tox"** files (TouchDesigner).
- A diff tool for **".uasset"** files (Unreal Engine).

## Installation

The tools can be downloaded from this repository using **npx**. You can use the command `npx github:collegebdeb/git-tools` to select the tools to install. All the tools will be selected by default.

**Terminal**

```
npx github:collegebdeb/git-tools
```

The tools for large files and locked files are `pre-commit` scripts that run using **[Husky](https://typicode.github.io/husky/)**. If one or many of theses scripts are selected, **Husky** will automatically be added to the project. If the project is not already using **node_modules**, `node_modules/` will automatically be added to the project's `.gitignore` file.

The merge tool for **".tox"** files and the diff tool for **".uasset"** files are automatically setup upon install to be opened when the command `git mergetool` is launched during a merge conflict.

The tools are being setup locally on the git repository. If a project using these tools is cloned, the tools need to be re-initialized. The tools for large files and locked files can be re-initialized using the command `npm install` _(the same command than for Husky)_. The merge tool and the diff tool can be re-initialized using the commands `npm run toxdiff` and `npm run uassetdiff` respectively.

> **Note** : Since npm version 12, you need to explicitly allow npm to download packages from GitHub. It can be done by adding the `--allow-git=all` flag to the npx command in your terminal or by adding an **".npmrc"** file to your project root.

**.npmrc**

```
allow-git=all
```

## How does it work ?

### Large file checker

- A JavaScript file that checks the size of every staged file before every commit.
- If one or many files being committed are larger than 20GB, and error message prompting the user to reduce the file size will be shown.

### Locked file checker

- A JavaScript file that checks every staged file before to see if they were locked by another contributor before every commit.
- If one or many files being committed are locked, and error message telling the user that the file cannot be committed will be shown.

### uasset diff tool

- A Python script that launches Unreal Engine's built in Diff tool using the current file and the incoming file from git.
- Since Unreal Engine's Diff tool doesn't allow the user to select the file to keep, a small window letting the user select the version to keep will also open.
- The Diff tool will open using the current version of the uproject.

### tox merge tool

- A Python script that launches a TouchDesigner project containing 2 panes, each containing the current version and incoming version of the file respectively.
- Using this tool, it is possible to make changes to the operators before choosing one. Both files can be selected and edited.
- Saving will prompt the user to select the version to keep.
- If the operator contains a relative link to an external file (image, sound, text, etc), the text field "Set Root Folder" at the bottom of the left pane can be used to set the root from which the relative paths should be checked.

## Requirements

- Node.js
- Python
- TouchDesigner ^2025 (for merge tool)
- Unreal Engine ^5 (for diff tool)

## Tested On

Windows 11
