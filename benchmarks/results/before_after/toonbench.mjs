import fs from 'node:fs'; import path from 'node:path'; import { pathToFileURL } from 'node:url';
const { encode, decode } = await import(pathToFileURL(path.resolve(process.env.TOON_MODULE)).href);
const dir = process.argv[2]; let sink;
function time(op){ let end=performance.now()+600, n=0; while(performance.now()<end){ sink=op(); n++; }
  const per=Math.max(1,Math.round(n*40/600)); const b=[];
  for(let k=0;k<11;k++){ const s=performance.now(); for(let i=0;i<per;i++) sink=op(); b.push((performance.now()-s)*1000/per); }
  b.sort((x,y)=>x-y); return b[5]; }
const out=['ds\tformat\tpayload_bytes\tenc_us\tdec_us\tjson_enc_us\tjson_dec_us\troundtrip'];
for (const f of fs.readdirSync(dir).filter(f=>f.endsWith('.json')).sort()) {
  const js=fs.readFileSync(path.join(dir,f),'utf8'); const data=JSON.parse(js); const t=encode(data);
  const rt = JSON.stringify(decode(t))===JSON.stringify(data)?'ok':'MISMATCH';
  out.push([f.replace('.json',''),'TOON',Buffer.byteLength(t),time(()=>encode(data)).toFixed(1),time(()=>decode(t)).toFixed(1),time(()=>JSON.stringify(data)).toFixed(1),time(()=>JSON.parse(js)).toFixed(1),rt].join('\t'));
}
fs.writeFileSync(process.argv[3], out.join('\n')+'\n');
