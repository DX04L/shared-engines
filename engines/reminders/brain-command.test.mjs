import assert from 'node:assert/strict'
import {parseReminderCommand as parse} from './brain-command.mjs'
const now=Date.parse('2026-12-13T01:00:00+08:00')
const cases=[
 ['五分鐘後提醒我拿包裹','ready','2026-12-12T17:05:00.000Z'],
 ['提醒我明天早上九點開會','ready','2026-12-14T01:00:00.000Z'],
 ['提醒我明天九點開會','clarify'],['提醒我開會','clarify'],
 ['明天早上九點開會','not-reminder'],['不要提醒我拿包裹','clarify'],
 ['提醒我2026-02-30 09:00 開會','clarify'],['提醒我今天凌晨一點開會','clarify'],
 ['提醒我明天晚上十二點開會','clarify']]
for(const [s,state,at] of cases){const r=parse(s,now);assert.equal(r.state,state,s);if(at)assert.equal(r.at,at,s)}
console.log('PASS Brain Dump command parsing')
