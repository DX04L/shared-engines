import { execFileSync } from 'node:child_process';
import { realpathSync } from 'node:fs';
import { pathToFileURL } from 'node:url';

// Read-only local preflight. Never writes refs, commits, files or remote settings.
const sha = /^[a-f0-9]{40}$/;
const protectedBranch = /^(main|master|lf-mount|production|release(?:\/|$)|backup\/)/;
const sensitivePath = /(^|\/)(\.env(?:\..*)?|\.npmrc|\.netrc|id_(rsa|ed25519)|[^/]*service[-_]?account[^/]*\.json|[^/]+\.(pem|p12|pfx|key))$/i;
const controlPath = /(^|\/)(\.github\/|testing-engine\/|tests\/|firestore\.rules$|engines\/execution\/git-safety\/)/;

export function inspect({cwd, expectedRoot, base, head, branch, baseRef}) {
  const errors = [], review = [];
  if (!sha.test(base || '') || !sha.test(head || '')) return {ok:false,errors:['Full expected base and head SHA required'],review};
  if (!branch || protectedBranch.test(branch)) errors.push('Protected or missing working branch');
  if (!/^refs\/remotes\/[A-Za-z0-9._-]+\/[A-Za-z0-9._/-]+$/.test(baseRef || '')) errors.push('Explicit fetched remote base ref required');
  if (errors.length) return {ok:false,errors,review};
  const git = (...args) => execFileSync('git',args,{cwd,encoding:'utf8',maxBuffer:32*1024*1024,stdio:['ignore','pipe','pipe']}).trimEnd();
  try {
    if (realpathSync(git('rev-parse','--show-toplevel')) !== realpathSync(expectedRoot)) errors.push('Repository root mismatch');
    if (git('symbolic-ref','--short','HEAD') !== branch) errors.push('Working branch mismatch');
    if (git('rev-parse','HEAD') !== head) errors.push('Head SHA mismatch');
    if (git('rev-parse','--verify',baseRef) !== base) errors.push('Fetched base SHA mismatch');
    if (git('status','--porcelain','--untracked-files=all')) errors.push('Uncommitted or untracked files');
    try { git('merge-base','--is-ancestor',base,head); } catch { errors.push('Head does not contain expected base'); }
    const tokens=git('diff','--name-status','--no-renames','-z',base,head).split('\0');
    const changes=[];
    for(let i=0;i+1<tokens.length;i+=2){
      const status=tokens[i], path=tokens[i+1];
      if (!status || !path) continue;
      changes.push({status,path});
      if(status==='D') review.push({path,reason:'Deleted file requires independent review'});
      if(status==='T') review.push({path,reason:'File type changed'});
      if(status!=='D' && sensitivePath.test(path)) errors.push('Potential secret-bearing path: '+path);
      if(controlPath.test(path)) review.push({path,reason:'Test, policy or security control changed'});
    }
    return {ok:errors.length===0&&review.length===0,errors,review,changes,base,head,branch};
  } catch { return {ok:false,errors:[...errors,'Git inspection failed; do not proceed'],review}; }
}
if (process.argv[1] && import.meta.url===pathToFileURL(process.argv[1]).href) {
  const [cwd,expectedRoot,base,head,branch,baseRef]=process.argv.slice(2);
  const result=inspect({cwd,expectedRoot,base,head,branch,baseRef});
  console.log(JSON.stringify(result,null,2));
  process.exitCode=result.ok?0:1;
}
