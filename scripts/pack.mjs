import {NodeIO} from '@gltf-transform/core'; import {ALL_EXTENSIONS} from '@gltf-transform/extensions'; import {PropertyType} from '@gltf-transform/core'; import {dedup,weld,join,prune,quantize,meshopt,reorder} from '@gltf-transform/functions'; import {MeshoptEncoder,MeshoptDecoder} from 'meshoptimizer'; import fs from 'fs';
await MeshoptEncoder.ready; await MeshoptDecoder.ready;
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.encoder':MeshoptEncoder,'meshopt.decoder':MeshoptDecoder});
for(const f of ['car','track']){const d=await io.read(`work/${f}.glb`);
 for(const m of d.getRoot().listMeshes())for(const p of m.listPrimitives()){for(const s of p.listSemantics())if(/^TEXCOORD_[1-9]/.test(s)||/^COLOR_[1-9]/.test(s)||(f=='track'&&s.startsWith('COLOR')))p.setAttribute(s,null)}
 const tex=/Badge|Plate(F|R)|TailLamp|Gauges|Screen|Carbon|Tyre|Engine/;
 if(f=='car')for(const m of d.getRoot().listMeshes())for(const p of m.listPrimitives())if(!tex.test(p.getMaterial()?.getName()||''))p.setAttribute('TEXCOORD_0',null);
 await d.transform(dedup({propertyTypes:[PropertyType.ACCESSOR,PropertyType.MESH]}),join({keepNamed:false}),prune({keepAttributes:true}),weld(),meshopt({encoder:MeshoptEncoder,level:'medium',quantizePosition:f=='car'?14:16,quantizeNormal:10,quantizeTexcoord:14,quantizeColor:8}));
 fs.mkdirSync('site',{recursive:true}); await io.write(`site/${f}.glb`,d); console.log(f,fs.statSync(`site/${f}.glb`).size, d.getRoot().listNodes().map(n=>n.getName()).slice(0,60).join(' '), d.getRoot().listMaterials().map(m=>m.getName()).join(' '))}
