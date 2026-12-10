#!/usr/bin/env node
// Experimental v2: preserves v1 behavior; adds circle+digit answer candidates and same-line anchors. No consumer switch or automatic acceptance.
function extractCandidates(paper,answer){
  const parse = raw=>{
    const sections=new Map();let section=null,current=null;
    for(const line of raw.replace(/([^\s])([ \t]+)(?=[（(][ \t]*(?:[○〇ＯO╳×XＸ√✓ⅴ]?[ \t]*[1-9１-９]?)[ \t]*[）)][ \t]*\d{1,3}[.．、])/gu,"$1\n").split(/\r?\n/)){
      const heading=line.match(/^\s*([一二三四五六七八九十]+)[、．.]\s*(.{1,30}?題)/);
      if(heading){section=heading[1];current=null;continue;}
      const q=line.match(/^\s*[（(]\s*([○〇ＯO╳×XＸ√✓ⅴ1-9１-９]?|[○〇ＯO][ \t]*[1-9１-９])\s*[）)]\s*(\d{1,3})\s*[.．、]\s*(.*)$/u);
      if(section&&q){const key=section+":"+q[2];current={key,mark:q[1].normalize("NFKC").replace(/^[○〇O][ \t]*(?=[1-9]$)/u,""),lines:[q[3]]};if(!sections.has(key))sections.set(key,[]);sections.get(key).push(current);}
      else if(current)current.lines.push(line);
    }
    return sections;
  };
  const p=parse(paper),a=parse(answer),rows=[];
  const normalize=s=>s.normalize("NFKC").replace(/\s+/gu,"");
  for(const [key,ps] of p){const as=a.get(key)||[];if(ps.length!==1||as.length!==1){rows.push({key,status:"ambiguous-or-missing",requiresAiReview:true,frequencyEligible:false});continue;}
    const x=ps[0],y=as[0];const identical=normalize(x.lines.join(""))===normalize(y.lines.join(""));
    rows.push({key,mark:y.mark||null,status:!identical?"text-diff-review":!y.mark?"missing-inline-mark":"exact-text-candidate",requiresAiReview:true,frequencyEligible:false});
  }
  const gaps=[]; for(const [side, map] of [["paper",p],["answer",a]]){const groups=new Map();for(const key of map.keys()){const [section,n]=key.split(":");if(!groups.has(section))groups.set(section,[]);groups.get(section).push(Number(n));}for(const [section,nums] of groups){const seen=new Set(nums);for(let n=1;n<=Math.max(...nums);n++)if(!seen.has(n))gaps.push({side,section,number:n});}} return {schema:"exam-pair-candidates-v1",paperAnchors:p.size,answerAnchors:a.size,rows,gaps,answerOnlyAnchors:[...a.keys()].filter(k=>!p.has(k)),verified:false,frequencyEligible:false};
}

if(require.main===module){const fs=require("node:fs"),assert=require("node:assert/strict");if(process.argv[2]==="--test"){const t=extractCandidates("一、是非題\n( )1.甲\n( )2.乙\n二、選擇題\n( )1.丙","一、是非題\n( ○ )1.甲\n( × )2.修改\n二、選擇題\n( )1.丙");assert.deepEqual(t.rows.map(x=>x.status),["exact-text-candidate","text-diff-review","missing-inline-mark"]);assert.equal(t.verified,false);const s=extractCandidates("二、選擇題\n（ ）1.甲 ○１ A （ ）2.乙","二、選擇題\n（○４）1.甲 ○１ A （○２）2.乙");assert.deepEqual(s.rows.map(x=>x.mark),["4","2"]);assert(s.rows.every(x=>x.requiresAiReview&&!x.frequencyEligible));assert.equal(extractCandidates("一、是非題\n( )1.甲\n( )1.乙","一、是非題\n( ○ )1.甲").rows[0].status,"ambiguous-or-missing");const g=extractCandidates("一、是非題\n( )1.甲\n( )3.乙","一、是非題\n( ○ )1.甲\n( )3.丙");assert.equal(g.rows[1].status,"text-diff-review");assert.equal(g.gaps.length,2);console.log("v2 candidate regression tests passed");}else{if(process.argv.length!==4)throw Error("Usage: node exam_pair_candidates_v2.cjs paper.txt answer.txt");console.log(JSON.stringify(extractCandidates(fs.readFileSync(process.argv[2],"utf8"),fs.readFileSync(process.argv[3],"utf8")),null,2));}}
module.exports={extractCandidates};
