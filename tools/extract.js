const fs=require('fs');const s=fs.readFileSync(__dirname+'/../index.html','utf8');
const get=n=>{const i=s.indexOf('\nconst '+n+'=');if(i<0)return [];const j=s.indexOf(';\n',i);return eval(s.slice(i+7+n.length+1,j))};
process.stdout.write(JSON.stringify({D:get('D'),CA:get('CA'),R:get('R'),EP:get('EP')}));
