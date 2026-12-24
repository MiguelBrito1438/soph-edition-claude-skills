import * as T from "three";
import { RoundedBoxGeometry } from "./rounded.js";

const rad = Math.PI / 180;
const clamp = v => Math.max(0, Math.min(1, v));
const centro = {x: 0, y: 0, z: 0, rx: 0, ry: 0, rz: 0, escala: 1, opacidade: 1, revelar: 1};

function estado(d, defaults, tl) {
  const pose = {...centro, ...defaults};
  for (const k of Object.keys(pose)) if (k in d) pose[k] = d[k];
  for (const {de, ate, para, curva} of d.movimentos || []) {
    const ease = curva === "linear" ? "none" : CustomEase.create("", curva.join(","));
    tl.to(pose, {...para, duration: ate-de, ease, lazy: false}, de);
  }
  return pose;
}

async function carregar(o) {
  if (!o.src) return;
  const img = new Image();
  img.src = o.src;
  await img.decode();
  return img;
}

function componente3D(o, imagem) {
  const w = o.largura ?? 1, h = o.altura ?? 1, d = o.profundidade ?? .1;
  const r = o.raio ?? .5;
  let geo;
  switch (o.tipo) {
    case "caixa":
      geo = o.arredondar ? new RoundedBoxGeometry(w,h,d,4,o.arredondar) : new T.BoxGeometry(w,h,d);
      break;
    case "cilindro":
      geo = new T.CylinderGeometry(r,r,d,96);
      geo.rotateX(Math.PI/2);
      break;
    case "anel": geo = new T.TorusGeometry(r,o.tubo ?? .02,20,112); break;
    case "esfera": geo = new T.SphereGeometry(r,72,48); break;
    default: throw Error("Geometria desconhecida");
  }
  const mat = new T.MeshStandardMaterial({
    color: o.cor ?? "#ffffff", roughness: o.rugosidade ?? .7, metalness: o.metal ?? 0
  });
  let materials = mat;
  if (imagem) {
    const tex = new T.Texture(imagem);
    tex.colorSpace = T.SRGBColorSpace;
    tex.needsUpdate = true;
    const face = mat.clone();
    face.color.set(0xffffff);
    face.map = tex;
    materials = o.tipo === "caixa" ? [mat,mat,mat,mat,face,mat] : [mat,face,mat];
  }
  const mesh = new T.Mesh(geo, materials);
  mesh.castShadow = !!o.sombra;
  mesh.receiveShadow = true;
  return mesh;
}

function pose3D(obj, p) {
  obj.position.set(p.x,p.y,p.z);
  obj.rotation.set(p.rx*rad,p.ry*rad,p.rz*rad,"YXZ");
  obj.scale.setScalar(p.escala);
  if (obj.isMesh) {
    for (const mat of [].concat(obj.material)) {
      mat.opacity = clamp(p.opacidade);
      mat.transparent = mat.opacity < 1;
      mat.depthWrite = !mat.transparent;
    }
  }
}

function palco(m,w,h,timeline) {
  const renderer = new T.WebGLRenderer({alpha:true, antialias:true, preserveDrawingBuffer:true});
  renderer.setSize(w,h,false);
  renderer.outputColorSpace = T.SRGBColorSpace;
  const scene = new T.Scene(), group = new T.Group();
  const camera = new T.PerspectiveCamera(2*Math.atan(.25)/rad,w/h,.02,100);
  const cam = estado(m.camera ?? {}, {z:4}, timeline);
  const gp = estado(m.grupo ?? {}, {}, timeline);
  const l = m.luz ?? {};
  const sun = new T.DirectionalLight(0xffffff, l.intensidade ?? 2.3);
  sun.position.set(l.x ?? -3, l.y ?? 4, l.z ?? 5);
  if (m.elementos.some(o => o.sombra)) {
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = T.PCFSoftShadowMap;
    sun.castShadow = true;
    sun.shadow.mapSize.set(2048,2048);
    Object.assign(sun.shadow.camera,{left:-2,right:2,bottom:-2,top:2,near:.05,far:35});
    sun.shadow.camera.updateProjectionMatrix();
    sun.shadow.normalBias = .001;
  }
  scene.add(group,sun,new T.HemisphereLight(0xffffff,0xcacaca,l.ambiente ?? 1.55));
  return {group, draw(ctx,dx,dy) {
    pose3D(group,gp);
    camera.position.set(cam.x,cam.y,cam.z);
    camera.lookAt(0,0,0);
    camera.setViewOffset(w,h,0,0,w,h);
    if (m.foco) {
      // Apertura discreta. Mantém o plano de foco imóvel ao deslocar a lente.
      camera.translateX(dx);
      camera.translateY(dy);
      const k = 2*h/m.foco.distancia;
      camera.setViewOffset(w,h,-dx*k,dy*k,w,h);
    }
    renderer.render(scene,camera);
    ctx.drawImage(renderer.domElement,0,0);
  }};
}

function plano(ctx, item, pan, w, h) {
  const {o,p,img,path} = item;
  const a = (o.largura ?? .3)*w, b = (o.altura ?? .1)*h;
  ctx.save();
  ctx.translate((p.x+pan.x*p.z)*w, (p.y+pan.y*p.z)*h);
  ctx.rotate(p.rz*rad);
  ctx.scale(p.escala,p.escala);
  ctx.globalAlpha = clamp(p.opacidade);
  ctx.fillStyle = ctx.strokeStyle = o.cor ?? "#ffffff";
  if (o.tipo === "texto") {
    const font = o.fonte || "Arial";
    ctx.font = (o.peso ?? 500)+" "+b+"px "+JSON.stringify(font)+", sans-serif";
    ctx.textBaseline = "middle";
    ctx.textAlign = "center";
    const width = ctx.measureText(o.texto).width;
    if (o.largura && width > a+1) throw Error("Texto excede a largura prevista: "+o.texto);
    if (p.revelar < 1) {
      ctx.beginPath(); ctx.rect(-width/2,-b,clamp(p.revelar)*width,2*b); ctx.clip();
    }
    ctx.fillText(o.texto,0,0);
  } else {
    ctx.translate(-a/2,-b/2);
    if (p.revelar < 1) {
      ctx.beginPath(); ctx.rect(0,-b,clamp(p.revelar)*a,b*3); ctx.clip();
    }
    if (o.tipo === "imagem") ctx.drawImage(img,0,0,a,b);
    if (o.tipo === "retangulo") {
      ctx.beginPath(); ctx.roundRect(0,0,a,b,(o.arredondar ?? 0)*h); ctx.fill();
    }
    if (o.tipo === "traco") {
      ctx.scale(a/100,b/100);
      ctx.lineCap = ctx.lineJoin = "round";
      ctx.lineWidth = o.espessura ?? 1;
      ctx.stroke(path);
    }
  }
  ctx.restore();
}

function canvas(w,h) {
  const c = document.createElement("canvas");
  c.width = w; c.height = h;
  return c.getContext("2d", {willReadFrequently: true});
}

export async function criar({w,h,motion:m,motor,n}) {
  gsap.registerPlugin(CustomEase);
  const tl = gsap.timeline({paused:true, defaults:{ease:"none",lazy:false}});
  tl.to({tempo:0},{tempo:1,duration:1},0);
  const pan = estado(m.paralaxe ?? {},{},tl);
  const world = motor === "3D" ? palco(m,w,h,tl) : null;
  const solids = [], layers = [];
  for (const o of m.elementos) {
    const img = await carregar(o);
    if (["caixa","cilindro","anel","esfera"].includes(o.tipo)) {
      const mesh = componente3D(o,img);
      world.group.add(mesh);
      solids.push({mesh,p:estado(o,{},tl)});
    } else {
      layers.push({o,img,p:estado(o,{x:.5,y:.5},tl),path:o.caminho ? new Path2D(o.caminho) : null});
    }
  }
  gsap.ticker.sleep();
  const out = canvas(w,h), sample = canvas(w,h);
  const samples = m.foco ? 12 : m.rastro ? 6 : 1;
  return (index, ajuste = {x:0,y:0,k:1}) => {
    out.clearRect(0,0,w,h);
    out.save();
    out.translate(ajuste.x*w,ajuste.y*h);
    out.scale(ajuste.k,ajuste.k);
    out.globalCompositeOperation = "lighter";
    out.globalAlpha = 1/samples;
    for (let i=0;i<samples;i++) {
      const phase = (i+.5)/samples;
      const u = clamp((index+(phase-.5)*(m.rastro ?? 0))/(n-1));
      tl.time(u,true);
      sample.clearRect(0,0,w,h);
      for (const {mesh,p} of solids) pose3D(mesh,p);
      const radius = Math.sqrt(phase)*(m.foco?.abertura ?? 0);
      world?.draw(sample,radius*Math.cos(i*2.39996),radius*Math.sin(i*2.39996));
      for (const layer of layers) plano(sample,layer,pan,w,h);
      out.drawImage(sample.canvas,0,0);
    }
    out.restore();
    return out;
  };
}
