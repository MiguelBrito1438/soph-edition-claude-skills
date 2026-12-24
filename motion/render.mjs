/** Render offline. O navegador só lê módulos empacotados e dados locais do plano. */
import { chromium } from "playwright-core";
import { spawn } from "node:child_process";
import { once } from "node:events";
import { existsSync } from "node:fs";
import { readFile, writeFile } from "node:fs/promises";
import { join } from "node:path";
import { fileURLToPath } from "node:url";

const base = fileURLToPath(new URL(".",import.meta.url));
const [file,dest] = process.argv.slice(2);
const job = JSON.parse(await readFile(file,"utf8"));
const modules = new Map([
  ["/scene.js","cena.mjs"],
  ["/three.js","node_modules/three/build/three.module.js"],
  ["/three.core.js","node_modules/three/build/three.core.js"],
  ["/rounded.js","node_modules/three/examples/jsm/geometries/RoundedBoxGeometry.js"],
  ["/gsap.js","node_modules/gsap/dist/gsap.min.js"],
  ["/ease.js","node_modules/gsap/dist/CustomEase.min.js"]
]);

async function open() {
  const args = ["--disable-background-networking","--disable-extensions"];
  const programs = [process.env.SOPH_CHROME, chromium.executablePath(),
    "C:/Program Files/Google/Chrome/Application/chrome.exe",
    "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/usr/bin/chromium","/usr/bin/chromium-browser","/usr/bin/google-chrome"];
  const executablePath = programs.find(p=>p && existsSync(p));
  if (!executablePath) throw Error("Indique o executável do Chrome ou Chromium em SOPH_CHROME.");
  const browser = await chromium.launch({executablePath, headless:true, args});
  return browser;
}

async function load(browser) {
  const page = await browser.newPage({serviceWorkers:"block"});
  page.on("pageerror", e=>console.error(e.message));
  await page.route("**/*",async route=>{
    const url = new URL(route.request().url());
    if (url.origin!=="http://soph.invalid") return route.abort();
    if (url.pathname==="/") return route.fulfill({contentType:"text/html",body:
      '<!doctype html><meta charset="utf-8"><script type="importmap">{"imports":{"three":"/three.js"}}</script>'+
      '<script src="/gsap.js"></script><script src="/ease.js"></script>'});
    const mod = modules.get(url.pathname);
    if (!mod) return route.abort();
    return route.fulfill({path:join(base,mod),contentType:"application/javascript"});
  });
  await page.goto("http://soph.invalid/");
  await page.evaluate(async data=>{
    const {criar} = await import("/scene.js");
    window.render = await criar(data);
    window.frame = (index, ajuste) => render(index,ajuste).canvas.toDataURL().split(",")[1];
  },job);
  return page;
}

const maxError = (a,b)=> a && b ? Math.max(...a.map((v,i)=>Math.abs(v-b[i]))) : a===b ? 0 : 1;
const mean = arr=>arr.reduce((a,b)=>a+b,0)/arr.length;

async function sample(page,ajuste,prefix) {
  const marks=job.referencia.amostras, result=[];
  for (const [s,alvo] of marks) {
    const index=Math.round((s-marks[0][0])/(marks.at(-1)[0]-marks[0][0])*(job.n-1));
    const {png,caixa}=await page.evaluate(({index,ajuste})=>{
      const ctx = render(index,ajuste);
      const {width:w,height:h} = ctx.canvas;
      const pixels = ctx.getImageData(0,0,w,h).data;
      let x0=w,y0=h,x1=-1,y1=-1;
      for (let y=0;y<h;y++) for(let x=0;x<w;x++) {
        if (pixels[4*(y*w+x)+3]<32) continue;
        x0=Math.min(x0,x); x1=Math.max(x1,x);
        y0=Math.min(y0,y); y1=Math.max(y1,y);
      }
      return {png:ctx.canvas.toDataURL().split(",")[1],
        caixa:x1<0 ? null : [x0/w,y0/h,(x1-x0+1)/w,(y1-y0+1)/h]};
    },{index,ajuste});
    const imagem=prefix+"-"+result.length+".png";
    await writeFile(join(dest,imagem), Buffer.from(png,"base64"));
    result.push({s,index,alvo,caixa,erro:maxError(alvo,caixa),imagem});
  }
  return result;
}

async function comparar(page) {
  const antes=await sample(page,undefined,"prova");
  let selecionado=antes, ajuste, tentativa;
  const valid=antes.filter(a=>a.alvo && a.caixa);
  // Ajuste de registro único para preservar a trajetória, sem perseguir caixas quadro a quadro.
  if (valid.length>=2 && Math.max(...antes.map(a=>a.erro))>.012 &&
      antes.every(a=>a.erro<=.12)) {
    const k=Math.max(.94,Math.min(1.06,mean(valid.flatMap(({alvo:a,caixa:b})=>[a[2]/b[2],a[3]/b[3]]))));
    const desloc = i => mean(valid.map(({alvo:a,caixa:b})=>a[i]+a[i+2]/2-k*(b[i]+b[i+2]/2)));
    const proposta={k,x:desloc(0),y:desloc(1)};
    if (Math.max(Math.abs(proposta.x+(k-1)/2),Math.abs(proposta.y+(k-1)/2))<=.05) {
      tentativa=await sample(page,proposta,"ajuste");
      if (tentativa.every((a,i)=>a.erro<=antes[i].erro+.003) &&
          mean(tentativa.map(a=>a.erro))<mean(antes.map(a=>a.erro))-.001) {
        ajuste=proposta; selecionado=tentativa;
      }
    }
  }
  const revisar=selecionado.some(a=>a.erro>.04);
  const report={motor:job.motor,antes,tentativa,ajuste,selecionado,revisar,
    medida:"Caixa alfa da camada inteira. Não mede intenção, aparência de IA ou sincronismo labial."};
  await writeFile(join(dest,"comparacao.json"),JSON.stringify(report,null,2));
  return {ajuste,revisar};
}

async function encode(page,ajuste) {
  const p=spawn("ffmpeg",["-hide_banner","-loglevel","error","-n","-f","image2pipe",
    "-framerate",job.fps,"-vcodec","png","-i","pipe:0","-an","-c:v","qtrle","-pix_fmt","argb",
    join(dest,"camada.mov")],{stdio:["pipe","ignore","inherit"],windowsHide:true});
  const done = once(p,"close");
  let failed;
  p.stdin.on("error",err=>{failed=err;});
  try {
    for(let i=0;i<job.n;i++) {
      const png=await page.evaluate(([i,a])=>window.frame(i,a),[i,ajuste]);
      if (failed) throw failed;
      await new Promise((ok,fail)=>p.stdin.write(Buffer.from(png,"base64"),err=>err?fail(err):ok()));
    }
    p.stdin.end();
    const [code]=await done;
    if (code!==0) throw Error("Falha ao codificar a camada.");
  } finally {
    if (p.exitCode===null) p.kill();
  }
}

const browser=await open();
try {
  const page=await load(browser);
  const {ajuste,revisar}=await comparar(page);
  if (Number.isInteger(job.quadro_storyboard)) {
    const png=await page.evaluate(([i,a])=>window.frame(i,a),[job.quadro_storyboard,ajuste]);
    await writeFile(join(dest,"camada.png"),Buffer.from(png,"base64"));
  } else if (!revisar || !job.final) {
    await encode(page,ajuste);
  }
} finally {
  await browser.close();
}
