import { parseArgs } from 'node:util';
import { execSync, execFileSync } from 'child_process';
import { fileURLToPath } from 'url';
import path from 'node:path';

const __dirname = path.dirname(fileURLToPath(import.meta.url));

const { values } = parseArgs({
    options: {
        flag: {
            type: 'string',
            default: "",
        }
    },
});

if (values.flag) {
    installMergeTool(values.flag, path.join(__dirname, ".mergetools", values.flag));
}

export default function installMergeTool(tool, destPath) {
    const setupCommand = `git config --local merge.tool ${tool}diff`;
    const launcherCommand = ["git", ["config", `mergetool.${tool}diff.cmd`, `python "${destPath}/launcher.py" "$LOCAL" "$REMOTE" "$MERGED"`]];
    execSync(setupCommand);
    execFileSync(...launcherCommand);
}