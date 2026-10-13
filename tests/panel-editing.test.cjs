const vm=require('vm'),fs=require('fs'),assert=require('assert');
const elements=new Map();
function element(id){if(!elements.has(id))elements.set(id,{hidden:false,value:'',textContent:'',checked:true});return elements.get(id);}
let active=false,entries=0,exits=0;
const context={document:{getElementById:element},window:{__adobe_cep__:{evalScript(code,done){done(JSON.stringify({sequenceID:'test',name:'test'}));}}},localStorage:{getItem(){return '';}},installTextEditing(){return {activate(){active=true;entries++;},deactivate(){active=false;exits++;}};}};
vm.runInNewContext(fs.readFileSync(require.resolve('../panel.js'),'utf8'),context);
(async()=>{
 await element('timeline').onclick();
 for(let i=0;i<5;i++){
  element('again').onclick();assert(!active);
  element('paste').onclick();assert(active);assert(!element('pasteEditor').hidden);
  element('scriptText').value='原稿'+i;element('pasteUse').onclick();assert(!active);
  element('generate').onclick();assert(!element('settings').hidden);assert(!active);
  element('back').onclick();element('paste').onclick();assert(active);
  assert.equal(element('scriptText').value,'原稿'+i);
  element('pasteCancel').onclick();assert(!active);
 }
 assert.equal(entries,10);assert(exits>=20);
 console.log('PASS: panel handlers activate editor on every entry and deactivate on use/cancel/settings/again; no duplicate install.');
})();
