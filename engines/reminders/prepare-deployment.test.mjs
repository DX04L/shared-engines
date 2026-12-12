import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {renderConfig} from './prepare-deployment.mjs'
const t=readFileSync(new URL('./wrangler.toml.example',import.meta.url),'utf8')
const good={databaseId:'aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee',project:'demo-firebase'}
const c=renderConfig(t,good)
assert.ok(c.includes(good.databaseId)&&c.includes(good.project))
assert.ok(!c.includes('REPLACE_WITH_'))
assert.ok(c.includes('workers_dev = false')&&c.includes('REMINDER_DELIVERY_ENABLED = "0"'))
for(const o of [{...good,databaseId:'placeholder'},{...good,databaseId:'00000000-0000-0000-0000-000000000000'},{...good,project:'project"\nworkers_dev=true'}])assert.throws(()=>renderConfig(t,o))
assert.throws(()=>renderConfig(t.replace('workers_dev = false','workers_dev = true'),good))
console.log('PASS deployment configuration generation and fail-closed validation')
