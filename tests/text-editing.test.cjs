const assert=require('assert'),install=require('../text-editing.js');
const events=()=>({handlers:{},addEventListener(k,f){(this.handlers[k]||=[]).push(f);},emit(k,e={}){for(const f of this.handlers[k]||[])f(e);}});
let timers=new Map(),nextTimer=0;
const win=Object.assign(events(),{setTimeout(f){timers.set(++nextTimer,f);return nextTimer;},clearTimeout(id){timers.delete(id);},innerWidth:400,innerHeight:700,Event:function(){}});
let registered=[],clip='追加',reads=0,commands=[];
const doc=Object.assign(events(),{defaultView:win,body:{appendChild(){}},createElement(){return Object.assign(events(),{style:{},offsetWidth:140,offsetHeight:150,children:[],setAttribute(){},appendChild(x){this.children.push(x);},remove(){},contains(){return false;}});},execCommand(command,ui,text){commands.push(command);if(command==='insertText'){const at=editor.selectionStart;editor.value=editor.value.slice(0,at)+text+editor.value.slice(editor.selectionEnd);editor.setSelectionRange(at+text.length,at+text.length);}return command!=='paste';}});
const editor=Object.assign(events(),{ownerDocument:doc,value:'前の文字',selectionStart:4,selectionEnd:4,focus(){doc.activeElement=this;},blur(){doc.activeElement=doc.body;},setSelectionRange(a,b){this.selectionStart=a;this.selectionEnd=b;},select(){this.setSelectionRange(0,this.value.length);}});
const session=install(editor,{registerKeyEventsInterest:x=>registered.push(x?JSON.parse(x):[])},{readText(){reads++;return clip;},writeText(t){clip=t;}});
session.activate();
assert(registered[1].some(k=>k.keyCode===9&&k.ctrlKey&&!k.metaKey));
assert(registered[1].some(k=>k.keyCode===0&&k.metaKey&&!k.ctrlKey));
editor.focus();
const event=x=>Object.assign({preventDefault(){this.prevented=true;},stopPropagation(){}},x);
function key(x){doc.emit('keydown',event(x));}
key({key:'v',code:'KeyV',ctrlKey:true});assert.equal(editor.value,'前の文字追加');assert.equal(reads,1);assert(!commands.includes('paste'));
key({key:'a',code:'KeyA',ctrlKey:true});assert.deepEqual([editor.selectionStart,editor.selectionEnd],[0,6]);
clip='置き換え';key({key:'v',code:'KeyV',metaKey:true});assert.equal(editor.value,clip);
editor.setSelectionRange(4,4);
editor.emit('pointerdown',event({button:2}));editor.emit('mousedown',event({button:2}));
editor.setSelectionRange(3,4);doc.emit('selectionchange');assert.deepEqual([editor.selectionStart,editor.selectionEnd],[4,4]);
editor.emit('contextmenu',event({clientX:10,clientY:20}));editor.setSelectionRange(3,4);doc.emit('selectionchange');assert.deepEqual([editor.selectionStart,editor.selectionEnd],[4,4]);
clip='追加';key({key:'v',ctrlKey:true});assert.equal(editor.value,'置き換え追加');
key({key:'\u0001',keyCode:1,ctrlKey:true});assert.equal(editor.selectionEnd,editor.value.length);
key({key:'c',code:'KeyC',metaKey:true});assert.equal(clip,editor.value);
console.log('PASS: Ctrl/Cmd paste and select-all, control-character fallback, right-click selection stays unchanged, no execCommand(paste) dependency.');

// A native export/import can discard registration without changing DOM activeElement.
// The next entry must recover even if no focus event is emitted (our fake focus emits none).
for(let pass=0;pass<5;pass++){
 session.deactivate();assert.deepEqual(registered.at(-1),[]);
 const previous=editor.value;key({key:'v',code:'KeyV',ctrlKey:true});assert.equal(editor.value,previous);
 doc.activeElement=editor;const before=registered.length;session.activate();
 assert(registered.length>=before+2);assert(registered.at(-1).length>0);
 clip='再編集'+pass;key({key:'a',code:'KeyA',ctrlKey:true});key({key:'v',code:'KeyV',ctrlKey:true});assert.equal(editor.value,clip);
}
session.deactivate();assert.equal(timers.size,0);
console.log('PASS: five generation/view-return cycles without focus events, inactive shortcuts ignored, pending focus cancelled.');
