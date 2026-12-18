const assert=require('node:assert/strict');
const C=require('../portal/lab-core.js');
const fs=require('node:fs');
const x=[1,2,3,4,0.5,6,1,3,1,2];
assert.deepEqual(C.validate(x),x);
assert.throws(()=>C.validate([3,2,3,4,.5,6,1,3,1,2]),/cumulative/);
assert.throws(()=>C.validate([1,2,3,4,5,6,1,3,1,2]),/Growth/);
const m={columns:[0],mean:[0],scale:[1],coef:[1],intercept:0};
assert.equal(C.detail(m,[0,0,0,1,0,1,0,0,0,0]).score,.5);
const met=C.metrics([0,1,1,0],[.2,.8,.8,.8]);
assert.ok(Math.abs(met.ap-2/3)<1e-12);assert.equal(met.auc,.75);
assert.equal(C.metrics([0,0],[1,0]).ap,null);
const header=['cutoff_month',...C.FEATURES,'target_180d'].join(',');
const sample=header+'\n202101,'+x.join(',')+',1';
const rows=C.parseCSV(sample);assert.equal(rows.length,1);assert.equal(rows[0].label,1);
assert.throws(()=>C.parseCSV(sample.replace('202101','202601')),/2021–2025/);
assert.throws(()=>C.parseCSV('vin,'+sample),/template/);
const b=C.budget([{month:'202101',label:0},{month:'202101',label:1},{month:'202102',label:1}],[.9,.8,.4],1);
assert.equal(b.selected,2);assert.equal(b.hits,1);assert.equal(b.precision,.5);assert.equal(b.row_recall,.5);
const noLabels=C.parseCSV(['cutoff_month',...C.FEATURES].join(',')+'\n202101,'+x.join(','));
assert.equal(C.evaluate(noLabels,{m},['m'],1).m.metrics.ap,null);
if(process.argv[2]){
 const models=JSON.parse(fs.readFileSync(process.argv[2]+'/models.json','utf8'));
 const replay=JSON.parse(fs.readFileSync(process.argv[2]+'/replay.json','utf8'));
 assert.equal(replay.rows.length,replay.sample_size);
 assert.deepEqual(models.features,C.FEATURES);
 let maxDelta=0;
 for(const p of models.parity)for(const [n,s] of Object.entries(p.scores)){
   const diff=Math.abs(C.detail(models.models[n],p.features).score-s);maxDelta=Math.max(maxDelta,diff);assert.ok(diff<1e-10,n+' score drift '+diff);
 }
 const rows=replay.rows.map((r,i)=>({id:String(i),month:String(r[0]),x:r.slice(1,-1),label:r.at(-1)}));
 const v=C.evaluate(rows,models.models,Object.keys(models.models),100);
 for(const [n,r] of Object.entries(v)){
   assert.ok(Math.abs(r.metrics.ap-replay.reference_sample_metrics[n].ap)<1e-8,n+' AP drift '+r.metrics.ap);
   assert.ok(Math.abs(r.metrics.auc-replay.reference_sample_metrics[n].auc)<1e-8,n+' AUC drift '+r.metrics.auc);
 }
 console.log('Verified frozen-model parity against Python: max absolute score difference',maxDelta);
 console.log('Verified browser AP and ROC-AUC against scikit-learn on',rows.length,'actual sample rows');
}
console.log('ADI browser core tests passed');

const archive=require('../portal/evidence.json');
for(const [limit,h,c,extra] of [[100,398,2,99],[500,1060,-104,233],[1000,1875,-87,224]]){
 const v=C.compareArchive(archive,limit);
 assert.deepEqual([v.positive_delta,v.campaign_delta,v.compare[0].additional_campaigns],[h,c,extra]);
}
assert.throws(()=>C.compareArchive(archive,250));
assert.throws(()=>C.validate([1,2,3,4,.5,6,3,4,0,3]),/Older/);
assert.throws(()=>C.metrics([1],[NaN]));
assert.deepEqual(b.ranks,[1,2,1]);
assert.equal(C.budget(noLabels,[.9],1).hit_range,null);
const ties=C.budget([{month:'202101',label:1},{month:'202101',label:0},{month:'202101',label:1}],[.8,.8,.8],2);
assert.deepEqual(ties.hit_range,[1,2]);
assert.equal(ties.tied_months,1);
assert.deepEqual(ties.indices,[0,1]);
if(process.argv[2]){
 const {models}=JSON.parse(fs.readFileSync(process.argv[2]+'/models.json'));
 const {rows}=JSON.parse(fs.readFileSync(process.argv[2]+'/replay.json'));
 const evaluated=C.evaluate(rows.map(r=>({month:r[0],x:C.validate(r.slice(1,-1)),label:r.at(-1)})),models,Object.keys(models),10);
 for(const [key,hits,low,high,tied] of [['graph_logistic',42,42,42,0],['logistic',32,31,33,10],['history_only',42,42,43,5]]){
  const b=evaluated[key].budget;
  assert.deepEqual([b.selected,b.hits,...b.hit_range,b.tied_months],[600,hits,low,high,tied]);
  assert.ok(b.indices.every(idx=>b.ranks[idx]<=10));
 }
}
console.log('Verified historical campaign comparisons, monthly ranks and boundary ties');
