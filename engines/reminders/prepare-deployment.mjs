// Generate a private Wrangler configuration from an explicitly confirmed D1 ID.
// No credentials, network requests, resource creation or deployment in this command.
import {readFileSync,writeFileSync} from 'node:fs'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
export function renderConfig(template,{databaseId,project}){
 if(!/^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i.test(databaseId||'')||/^0{8}-0{4}-0{4}-0{4}-0{12}$/.test(databaseId))throw Error('Provide the confirmed dedicated D1 database UUID')
 if(!/^[a-z][a-z0-9-]{3,62}$/.test(project||'')||project.endsWith('-'))throw Error('Provide the verified Firebase project ID')
 const a='REPLACE_WITH_D1_UUID',b='REPLACE_WITH_LF_FIREBASE_PROJECT'
 if(template.split(a).length!==2||template.split(b).length!==2||!template.includes('REMINDER_DELIVERY_ENABLED = "0"')||!template.includes('workers_dev = false'))throw Error('Unexpected or unsafe deployment template')
 return template.replace(a,databaseId).replace(b,project)
}
function main(args){
 const [databaseId,project,...rest]=args
 if(rest.length)throw Error('Usage: node prepare-deployment.mjs D1_UUID FIREBASE_PROJECT')
 const target=new URL('./wrangler.toml',import.meta.url)
 const config=renderConfig(readFileSync(new URL('./wrangler.toml.example',import.meta.url),'utf8'),{databaseId,project})
 // wx: do not overwrite an existing environment configuration.
 writeFileSync(target,config,{flag:'wx',mode:0o600})
 console.log('Created private wrangler.toml with delivery paused. No remote changes performed.')
}
if(process.argv[1]&&pathToFileURL(resolve(process.argv[1])).href===import.meta.url){
 try{main(process.argv.slice(2))}catch(err){console.error(err.message);process.exitCode=1}
}
