import {readFile,writeFile,copyFile,mkdir} from 'node:fs/promises';
import {resolve,extname,dirname,join} from 'node:path';
import {clinic} from '../src/clinic-config.js';
import {media} from '../src/media.js';

// Export the same source as a single file that opens without a local server.
// Background films are too large to inline, so the single file shows their first frames as photos.
// With --linked, photos and films are copied to a media/ folder next to the file instead.
const root=new URL('../',import.meta.url);
const args=process.argv.slice(2),linked=args.includes('--linked');
const output=resolve(args.find(arg=>!arg.startsWith('--'))||'preview.html');
const mime={'.png':'image/png','.jpg':'image/jpeg','.jpeg':'image/jpeg','.svg':'image/svg+xml','.webp':'image/webp','.mp4':'video/mp4','.webm':'video/webm','.woff2':'font/woff2'};
const embedded=async url=>`data:${mime[extname(url.pathname)]||'application/octet-stream'};base64,${(await readFile(url)).toString('base64')}`;
const inlineMedia={};
if(linked)await mkdir(join(dirname(output),'media'),{recursive:true});
for(const [key,value] of Object.entries(media)){
 const url=new URL(value);
 if(linked){const name=key+extname(url.pathname);await copyFile(url,join(dirname(output),'media',name));inlineMedia[key]='./media/'+name;}
 else inlineMedia[key]=/Film/.test(key)?'':await embedded(url);
}
const config=structuredClone(clinic);
for(const key of ['video','exteriorPhoto','clinicPhoto']){
 if(config[key]&&!/^(https?:|data:)/.test(config[key]))config[key]=await embedded(new URL(config[key],root));
}
let html=await readFile(new URL('index.html',root),'utf8');
// Inline every local stylesheet in the order index.html loads them.
const sheetTag=/<link rel="stylesheet" href="\.\/(assets\/[^"]+\.css)">/g;
const sheets=[...html.matchAll(sheetTag)].map(match=>match[1]);
let css='';
for(const name of sheets){
 const url=new URL(name,root);
 let content=await readFile(url,'utf8');
 for(const match of [...content.matchAll(/url\(['"]?(\.\/[^'"\)]+)['"]?\)/g)]){
  content=content.replaceAll(match[0],`url('${await embedded(new URL(match[1],url))}')`);
 }
 css+=content+'\n';
}
const scheduling=(await readFile(new URL('src/scheduling.js',root),'utf8')).replaceAll('export function','function');
const app=(await readFile(new URL('src/app.js',root),'utf8')).replace(/^import .*?;\n/gm,'');
const js=`const clinic=${JSON.stringify(config)};\nconst media=${JSON.stringify(inlineMedia)};\n${scheduling}\n${app}`;
let inlined=false;
html=html.replace(sheetTag,()=>{if(inlined)return '';inlined=true;return `<style>${css}</style>`;});
html=html.replace('<script type="module" src="./src/app.js"></script>',()=>`<script>${js.replaceAll('</script','<\\/script')}</script>`);
await writeFile(output,html);
console.log(`Exported ${output}`);
