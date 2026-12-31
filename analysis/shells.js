const {chromium}=require('playwright'),http=require('http'),fs=require('fs');
(async()=>{const d='/home/user/wiring/runs/shell_replay/';const s=http.createServer((q,r)=>{const f=d+(q.url==='/'?'index.html':q.url.slice(1));fs.existsSync(f)?r.end(fs.readFileSync(f)):(r.statusCode=404,r.end())}).listen(0);
const b=await chromium.launch(),u='http://localhost:'+s.address().port;
for(const [n,w,h] of [['sw',1240,900],['sp',390,844]]){const p=await b.newPage({viewport:{width:w,height:h}});p.on('pageerror',e=>console.log('ERR',e.message));await p.goto(u);await p.waitForTimeout(9000);
console.log(n,await p.evaluate(()=>[document.documentElement.scrollWidth,innerWidth,eat0.textContent,eat1.textContent,left0.textContent,now.textContent]));await p.screenshot({path:`${process.argv[2]}/${n}.png`,fullPage:true});}
await b.close();s.close()})()
