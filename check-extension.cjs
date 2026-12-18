const {chromium}=require('playwright'),path=require('path'),assert=require('assert/strict');
(async()=>{
 const ext=path.join(__dirname,'extension');
 const ctx=await chromium.launchPersistentContext('',{channel:'chromium',headless:true,args:['--disable-extensions-except='+ext,'--load-extension='+ext]});
 try{
 const p=ctx.pages()[0];
 await p.goto('chrome://extensions');
 const item=p.locator('extensions-item').filter({hasText:'ChromeOS-VT2-AI'});
 const id=await item.getAttribute('id',{timeout:5000});console.log('Loaded',id);
 const popup='chrome-extension://'+id+'/popup.html';
 await p.goto(popup);
 await p.waitForFunction(()=>document.querySelector('#status').textContent.includes('unavailable'),null,{timeout:3000});
 console.log('Restricted page correctly refused');
 await p.addInitScript(()=>{
 const canvas=document.createElement('canvas');canvas.width=800;canvas.height=400;
 const g=canvas.getContext('2d'); g.fillStyle='white';g.fillRect(0,0,800,400);g.fillStyle='black';g.font='28px sans-serif';g.fillText('Practice: 2x + 1 = 11',80,100);
 chrome.tabs.query=async()=>[{url:'https://example.org',windowId:1}];
 chrome.tabs.captureVisibleTab=async()=>canvas.toDataURL();
 });
 let count=0,width=0;
 await ctx.route('https://generativelanguage.googleapis.com/**',async route=>{
 count++;
 const req=route.request();const body=req.postDataJSON();
 width=Buffer.from(body.contents[0].parts[1].inline_data.data,'base64').readUInt32BE(16);
 await route.fulfill({json:{candidates:[{content:{parts:[{text:'Demo answer'}]}}]}});
 });
 await p.reload();
 await p.waitForFunction(()=>document.querySelector('#status').textContent.startsWith('Drag'),null,{timeout:3500});
 const b=await p.locator('canvas').boundingBox();
 await p.mouse.move(b.x+20,b.y+20);await p.mouse.down();await p.mouse.move(b.x+220,b.y+75);await p.mouse.up();
 assert.equal(count,0);
 await p.click('#send',{timeout:2000});assert.equal(count,0);
 await p.fill('#key','SYNTHETIC-TEST',{timeout:2000});
 await p.click('#send',{timeout:2000});
 await p.getByText('Demo answer').waitFor({timeout:3000});assert(width>380 && width<420);assert.equal(count,1);
 await p.click('summary'); await p.click('#forget');await p.getByText('Key removed from this session.').waitFor({timeout:2000});
 console.log('PASS: mock capture, manual crop width',width,'no early transmission, mock answer, forget key');
 }finally{await ctx.close()}
})().catch(e=>{console.error(e);process.exitCode=1})

