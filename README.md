# Git tools

## What is this?

This is a collection of tools to help users work with binary files in git.
This collection includes :

- A pre-commit script preventing the user from committing a file larger than 20GB.
- A pre-commit script preventing the user from committing a file that was locked by another user on the same branch.
- A merge tool for ".tox" files (TouchDesigner)
- A Diff tool for ".uasset" files (Unreal Engine)

## How does it work ?
### pre-commit scripts
- JavaScript files that run using Husky. If one or many of the scripts are selected, Husky will automatically be installed in your project. 
- Husky needs to be initiated in order for the scripts to run.
- "node_modules/" will automatically be added to your ".gitignore" file if it isn't already.

### uasset diff tool
- The ".uasset" Diff tool is a Python script that launches Unreal Engine's built in Diff tool using the current file and the incomming file from git.
- Since Unreal Engine's Diff tool dosen't allow the user to select the file to keep, a small window letting the user select the version to keep will also open.
- The Diff tool will open using the current version of the uproject.

### Tox merge tool
- The ".tox" merge tool launches a TouchDesigner project containing 2 panes, each containing the current version and incomming version of the file respectively.
- Using this tool, it is possible to make changes to the "tox" file before selecting one. Both files can be selected and edited.
- Saving will prompt the user to select the version to keep.

## Requirements

- Node.js
- Python
- TouchDesigner ^2025 (for merge tool)
- Unreal Engine ^5 (for diff tool)

## Tested On

Windows 11
