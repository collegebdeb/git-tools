import { parseArgs } from 'node:util';
import { execSync, execFileSync } from 'child_process';
import { fileURLToPath } from 'url';
import path from 'node:path';

const __dirname = path.dirname(fileURLToPath(import.meta.url));

const { values } = parseArgs({
  options: {
    flag: {
      type: 'string',
      default: '',
    },
  },
});

if (values.flag) {
  installMergeTool(values.flag);
}

export default function installMergeTool(tool) {
  const destPath = path.join(__dirname, '.mergetools', tool);

  execSync(`git config --local merge.tool ${tool}diff`);
  execFileSync('git', [
    'config',
    '--local',
    `mergetool.${tool}diff.cmd`,
    `python "${destPath}/launcher.py" "$LOCAL" "$REMOTE" "$MERGED"`,
  ]);
}
