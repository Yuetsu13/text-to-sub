const fs=require('fs'),vm=require('vm'),assert=require('assert'),path=require('path');
const source=fs.readFileSync(path.join(__dirname,'../host/main.jsx'),'utf8').replace(/^#include.*$/m,'');
const seq={sequenceID:'s'};
const ctx={app:{project:{activeSequence:seq}},JSON,encodeURIComponent};vm.createContext(ctx);vm.runInContext(source,ctx);
assert.equal(ctx.Kotoba.graphics,undefined);
seq.name='検証用';seq.end='12345';seq.getInPoint=()=>0;seq.getOutPoint=()=>135;ctx.app.encoder={ENCODE_ENTIRE:0};let exportCalls=[];seq.exportAsMediaDirect=(...args)=>{exportCalls.push(args);return true;};
ctx.File=()=>({exists:true,fsName:'audio-preset.epr',length:1024,open:()=>true,write:()=>{},close:()=>{}});
assert.equal(JSON.parse(ctx.Kotoba.selectTimeline()).name,'検証用');assert.equal(exportCalls.length,0);
assert(JSON.parse(ctx.Kotoba.exportTimelineAudio('other','audio.aif','bundled.epr')).error);assert.equal(exportCalls.length,0);
assert.equal(JSON.parse(ctx.Kotoba.exportTimelineAudio('s','audio.aif','bundled.epr')).path,'audio.aif','bundled.epr');assert.equal(exportCalls.length,1);assert.equal(exportCalls[0][2],0);
for(const returned of [0,1,false,undefined,'']){
 seq.exportAsMediaDirect=()=>returned;
 assert.equal(JSON.parse(ctx.Kotoba.exportTimelineAudio('s','audio.aif','bundled.epr')).path,'audio.aif','valid exported audio must be accepted regardless of host return value');
}
ctx.File=()=>({exists:true,fsName:'audio-preset.epr',length:0});assert(JSON.parse(ctx.Kotoba.exportTimelineAudio('s','audio.aif','bundled.epr')).error);
console.log('Timeline selection is read-only; full sequence export, changed selection and empty audio checks: PASS (mock)');
let captionCalls=0;const imported={name:'captions.srt'},bin={children:{numItems:0}};
ctx.app.project.rootItem={createBin:()=>bin};
ctx.app.project.importFiles=(files,suppress,dest)=>{assert.equal(dest,bin);bin.children[0]=imported;bin.children.numItems=1;return true;};
seq.createCaptionTrack=(item,offset)=>{assert.equal(item,imported);assert.equal(offset,0);captionCalls++;return true;};
assert.equal(JSON.parse(ctx.Kotoba.insertCaptions('s','captions.srt')).ok,true);
assert(JSON.parse(ctx.Kotoba.insertCaptions('changed','captions.srt')).error);assert.equal(captionCalls,1);
console.log('SRT timeline placement: PASS (mock)');
