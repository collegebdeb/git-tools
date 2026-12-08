#!/usr/bin/env node

import fs from 'fs';
import prompts from 'prompts';
import path from 'path';
import { fileURLToPath } from 'url';
import { execSync } from 'child_process';
import installMergeTool from './.mergetools/installer.js';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const templateDir = path.join(__dirname, 'template');
const mergeToolsDir = path.join(__dirname, '.mergetools');

// Checking if the current directory is a Git repository
function isGitRepository() {
  try {
    fs.statSync('.git');
    return true;
  } catch (err) {
    if (err.code === 'ENOENT') {
      return false;
    }
    throw err;
  }
}

function isPythonInstalled() {
  try {
    execSync('python --version', { stdio: 'ignore' });
    return true;
  } catch (err) {
    return false;
  }
}

if (!isGitRepository()) {
  console.log('❌ This is not a Git repository. Please run this script in the root of a Git repository.');
  process.exit(1);
}

function cancelled() {
  console.log('\n❌ Cancelled.');
  process.exit(1);
}

// Prompting the user to select features to implement
const { templates } = await prompts({
  type: 'multiselect',
  name: 'templates',
  message: 'Select the features to implement :',
  hint: 'Space to select, Enter to confirm',
  instructions: false,
  choices: [
    { title: 'File size limit on commit', value: 'check-size', selected: true },
    { title: 'Check locked files', value: 'check-locks', selected: true },
  ],
});

if (templates == undefined) cancelled();

const { merge_tools } = await prompts({
  type: 'multiselect',
  name: 'merge_tools',
  message: 'Select the merge tools to install :',
  hint: 'Space to select, Enter to confirm',
  instructions: false,
  choices: [
    { title: 'Merge tool for tox files (TouchDesigner ^2025)', value: 'tox', selected: true },
    { title: 'Diff tool for uasset files (Unreal Engine ^5.0)', value: 'uasset', selected: true },
  ],
});

if (merge_tools == undefined) cancelled();

if (!templates.length !== 0) {
  // Installing Husky in the users project
  console.log('\n Installing dependencies...');
  try {
    execSync('npm install --save-dev husky');
    execSync('npx husky init');
  } catch (error) {
    console.error('❌ Error installing dependencies:', error);
    process.exit(1);
  }

  // Adding the selected features to the .husky directory
  console.log('\n Adding the selected features to your project...');
  let preCommitContent = '';

  if (templates.includes('check-locks')) {
    const gitAttributesPath = '.gitattributes';
    try {
      if (!fs.existsSync(gitAttributesPath)) {
        console.log('\n Creating .gitattributes file...');
        fs.writeFileSync(gitAttributesPath, '');
      }
    } catch (error) {
      console.error('❌ Error creating .gitattributes file:', error);
      process.exit(1);
    }
  }

  templates.forEach((template) => {
    const sourcePath = path.join(templateDir, `${template}.js`);
    const destPath = `.husky/${template}.js`;

    try {
      fs.copyFileSync(sourcePath, destPath);
      preCommitContent += `node ${destPath}\n`;
    } catch (error) {
      console.error(`❌ Error copying ${sourcePath} to ${destPath}:`, error);
      process.exit(1);
    }
  });

  // Adding the pre-commit hook to the .husky/pre-commit file
  try {
    const preCommitPath = '.husky/pre-commit';
    fs.writeFileSync(preCommitPath, preCommitContent, { mode: 0o755 });
  } catch (error) {
    console.error('❌ Error writing pre-commit hook:', error);
    process.exit(1);
  }

  // Adds node_modules/ to .gitignore if not already present
  try {
    const gitignorePath = '.gitignore';
    if (!fs.existsSync(gitignorePath)) {
      console.log('\n Adding .gitignore file...');
      fs.writeFileSync(gitignorePath, 'node_modules/');
    } else {
      const gitignoreContent = fs.readFileSync(gitignorePath, 'utf8');
      if (!gitignoreContent.includes('node_modules/') && !gitignoreContent.includes('node_modules')) {
        console.log('\n Updating .gitignore file...');
        fs.appendFileSync(gitignorePath, '\nnode_modules/\n');
      } else {
        console.log('\n .gitignore file is already up to date.');
      }
    }
  } catch (error) {
    console.error('❌ Error updating .gitignore:', error);
    process.exit(1);
  }
}

if (!merge_tools.length !== 0) {
  console.log('\n Setting up merge tools...');

  if (!isPythonInstalled()) {
    console.error('❌ Python is not installed. Please install Python to use the merge tools.');
    process.exit(1);
  }

  try {
    // Prevents .orig from being created when using the merge tool
    execSync('git config mergetool.keepBackup false');

    // Copy the merge tool installer to the .mergetools directory
    const installerpath = path.join(mergeToolsDir, `installer.js`);
    fs.mkdirSync('.mergetools', { recursive: true });
    fs.copyFileSync(installerpath, '.mergetools/installer.js');

    merge_tools.forEach((tool) => {
      // Copy the merge tool files to the .mergetools directory
      const sourcePath = path.join(mergeToolsDir, tool);
      const destPath = `.mergetools/${tool}`;
      fs.cpSync(sourcePath, destPath, { recursive: true });

      // Configure Git to use the merge tool
      installMergeTool(tool);

      const packageJsonPath = 'package.json';
      if (!fs.existsSync(packageJsonPath)) {
        // Create a new package.json file if it doesn't exist
        fs.writeFileSync(packageJsonPath, JSON.stringify({}, null, 2));
      }

      // Adds a scripts attribute if it doesn't have one
      const packageJson = JSON.parse(fs.readFileSync(packageJsonPath, 'utf8'));
      if (!packageJson.scripts) {
        packageJson.scripts = {};
      }

      if (!packageJson.type || packageJson.type !== 'module') {
        packageJson.type = 'module';
      }

      // Add a script to package.json to register the merge tool
      const command = `node .mergetools/installer.js --flag=${tool}`;
      packageJson.scripts[`${tool}diff`] = command;

      // Add a prepare script to package.json
      if (!packageJson.scripts['prepare']) {
        packageJson.scripts['prepare'] = '';
      }

      if (packageJson.scripts['prepare'] === '') {
        packageJson.scripts['prepare'] = command;
      } else {
        packageJson.scripts['prepare'] += ` && ${command}`;
      }

      fs.writeFileSync(packageJsonPath, JSON.stringify(packageJson, null, 2));
    });
  } catch (error) {
    console.error('❌ Error setting up merge tools:', error);
    process.exit(1);
  }
}
