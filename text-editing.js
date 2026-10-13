/* CEP editing: explicit shortcuts and a menu that never changes the selection. */
function installTextEditing(editor, host, clipboard, reportError) {
 'use strict';
 const doc=editor.ownerDocument, win=doc.defaultView;
 let saved=null, menu=null, active=false, focusTimer=null;
 let register=()=>{},unregister=()=>{};
 const range=()=>[editor.selectionStart,editor.selectionEnd];
 const restore=r=>{editor.focus();editor.setSelectionRange(r[0],r[1]);};
 const stop=e=>{e.preventDefault();e.stopPropagation();};
 function close(){if(menu){menu.remove();menu=null;}saved=null;}
 function insert(text){
  if(!text)return;
  if(!doc.execCommand('insertText',false,text)){
   editor.setRangeText(text,editor.selectionStart,editor.selectionEnd,'end');
   editor.dispatchEvent(new win.Event('input',{bubbles:true}));
  }
 }
 function command(action){
  const selection=saved||range();close();restore(selection);
  try{
   if(action==='selectAll')editor.select();
   else if(action==='paste')insert(clipboard.readText());
   else if(action==='copy'||action==='cut'){
    if(selection[0]===selection[1])return;
    clipboard.writeText(editor.value.slice(selection[0],selection[1]));
    if(action==='cut')doc.execCommand('delete');
   }else doc.execCommand(action);
  }catch(e){if(reportError)reportError('クリップボードを操作できませんでした。もう一度お試しください。');}
 }
 // CEP key routing belongs to the editing view, not to the lifetime of the panel.
 if(host&&host.registerKeyEventsInterest){
  const keys=[];
  for(const keyCode of [0,6,7,8,9,16,65,67,86,88,89,90])
   for(const metaKey of [false,true])for(const ctrlKey of [false,true])
    for(const shiftKey of [false,true])if(metaKey||ctrlKey)
     keys.push({keyCode,metaKey,ctrlKey,shiftKey,altKey:false});
  register=()=>host.registerKeyEventsInterest(JSON.stringify(keys));
  unregister=()=>host.registerKeyEventsInterest('');
 }
 function cancelFocus(){if(focusTimer!==null){win.clearTimeout(focusTimer);focusTimer=null;}}
 function activate(){
  cancelFocus();close();active=true;
  // Export/import can leave CEP's native focus out of sync with document.activeElement.
  // Rebuild the host registration even when focus() would emit no new DOM event.
  unregister();register();editor.blur();editor.focus();
  focusTimer=win.setTimeout(()=>{
   focusTimer=null;
   if(!active)return;
   register();
   // Do not steal focus if the user has already chosen another control.
   if(doc.activeElement===editor||doc.activeElement===doc.body)editor.focus();
  },0);
 }
 function deactivate(){active=false;cancelFocus();close();unregister();if(doc.activeElement===editor)editor.blur();}
 editor.addEventListener('focus',()=>{if(active)register();});
 win.addEventListener('focus',()=>{if(active)register();});
 doc.addEventListener('keydown',event=>{
  if(!active||doc.activeElement!==editor)return;
  if(event.key==='Escape'){close();return;}
  if(event.isComposing||event.altKey||!(event.ctrlKey||event.metaKey)){close();return;}
  const control=event.key&&event.key.length===1&&event.key.charCodeAt(0)<27?String.fromCharCode(event.key.charCodeAt(0)+96):'';
  const key=(/^Key[A-Z]$/.test(event.code||'')?event.code.slice(3):
   /^[acvxyz]$/i.test(event.key||'')?event.key:control||String.fromCharCode(event.keyCode||event.which||0)).toLowerCase();
  const action={a:'selectAll',c:'copy',v:'paste',x:'cut',y:'redo',z:event.shiftKey?'redo':'undo'}[key];
  if(action){stop(event);command(action);}
 },true);
 function rightDown(event){
  if(active)register();
  if(event.button===2||(event.button===0&&event.ctrlKey)){
   if(!saved)saved=range();stop(event);restore(saved);
  }else close();
 }
 editor.addEventListener('pointerdown',rightDown,true);
 editor.addEventListener('mousedown',rightDown,true);
 editor.addEventListener('contextmenu',event=>{
  stop(event);const selection=saved||range();close();saved=selection;restore(saved);
  menu=doc.createElement('div');menu.className='editor-menu';menu.setAttribute('role','menu');
  for(const [action,label] of [['cut','切り取り'],['copy','コピー'],['paste','貼り付け'],['selectAll','すべて選択']]){
   const item=doc.createElement('button');item.type='button';item.textContent=label;item.setAttribute('role','menuitem');
   item.addEventListener('mousedown',stop);item.addEventListener('click',()=>command(action));menu.appendChild(item);
  }
  doc.body.appendChild(menu);
  menu.style.left=Math.max(0,Math.min(event.clientX,win.innerWidth-menu.offsetWidth))+'px';
  menu.style.top=Math.max(0,Math.min(event.clientY,win.innerHeight-menu.offsetHeight))+'px';
 },true);
 // CEF can apply selection after the mouse handler. Keep the original range while the menu is open.
 doc.addEventListener('selectionchange',()=>{
  if(saved&&(editor.selectionStart!==saved[0]||editor.selectionEnd!==saved[1]))editor.setSelectionRange(saved[0],saved[1]);
 });
 doc.addEventListener('mousedown',event=>{if(event.target!==editor&&(!menu||!menu.contains(event.target)))close();},true);
 win.addEventListener('blur',close);
 editor.addEventListener('paste',event=>{
  if(!active||!event.clipboardData)return;
  stop(event);const selection=saved||range();close();restore(selection);insert(event.clipboardData.getData('text/plain'));
 });
 return {activate,deactivate};
}
if(typeof module!=='undefined')module.exports=installTextEditing;
