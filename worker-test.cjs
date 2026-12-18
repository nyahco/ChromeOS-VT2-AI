const fs=require('node:fs'), vm=require('node:vm'), assert=require('node:assert/strict');
const events={}, alerts=[], requests=[];
const self={
  addEventListener:(name,fn)=>events[name]=fn,
  registration:{showNotification:async(title,options)=>alerts.push({title,...options})}
};
let shot={};
async function fetch(path,config){
  requests.push([path,JSON.parse(config.body)]);
  return {json:async()=>path==='/pending'?shot:{text:'Synthetic hint'}};
}
vm.runInNewContext(fs.readFileSync(__dirname+'/sw.js','utf8'),{self,fetch});
async function fire(name,action){
  let promise;
  events[name]({action,notification:{data:alerts.at(-1)?.data,close(){}},waitUntil:p=>promise=p});
  await promise;
}
(async()=>{
  await fire('push');
  assert.equal(alerts.at(-1).title,'ChromeOS-VT2-AI connected');
  shot={name:'practice.png',id:'test-id'};
  await fire('push');
  await fire('notificationclick','cancel');
  assert.equal(requests.filter(r=>r[0]==='/explain').length,0);
  await fire('push');
  await fire('notificationclick','explain');
  assert.equal(requests.at(-1)[1].id,shot.id);
  assert.equal(alerts.at(-1).body,'Synthetic hint');
  console.log('PASS: test alert, dismissed crop, approved crop, hint notification');
})().catch(e=>{console.error(e);process.exitCode=1});
