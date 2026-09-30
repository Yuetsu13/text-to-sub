/* UI strings are deliberately Japanese only. */
(function(){
'use strict';
const $=id=>document.getElementById(id);
const host=window.__adobe_cep__;
if(host&&host.registerKeyEventsInterest){
 document.addEventListener('focusin',e=>{if(/^(TEXTAREA|INPUT)$/.test(e.target.tagName)){host.registerKeyEventsInterest(JSON.stringify(Array.from({length:128},(_,keyCode)=>({keyCode}))));}});
 document.addEventListener('focusout',()=>host.registerKeyEventsInterest(''));
}
const node=window.cep_node ? window.cep_node.require : (typeof require==='function'?require:null);
const fs=node?node('fs'):null,path=node?node('path'):null,cp=node?node('child_process'):null;
const root=fs?decodeURIComponent(location.pathname).replace(/\/index.html$/,''):null;
const state={timeline:null,script:'',scriptText:'',python:localStorage.getItem('kotoba-python')||'',busy:false};
if(fs){try{Object.assign(state,JSON.parse(fs.readFileSync(path.join(root,'local-config.json'),'utf8')));}catch(e){}}
if(fs&&!state.python){const bundled=path.join(root,'runtime','venv','bin','python');if(fs.existsSync(bundled))state.python=bundled;}
function call(code){return new Promise((resolve,reject)=>{if(!host)return reject(new Error('Premiereのパネルで開いてください。'));host.evalScript(code,r=>r==='EvalScript error.'?reject(new Error('Premiereとの通信に失敗しました。')):resolve(r));});}
if(host&&root)call('$.evalFile('+JSON.stringify(path.join(root,'host','main.jsx'))+')').catch(e=>error(e.message));
function show(id){['inputs','pasteEditor','settings','progress','done'].forEach(k=>$(k).hidden=k!==id);$('error').hidden=true;}
function error(message){$('error').textContent=message;$('error').hidden=false;}
async function pick(kind){try{const p=await call('Kotoba.pick('+JSON.stringify(kind)+')');if(!p)return;const selected=decodeURIComponent(p);if(kind==='script'&&!/\.(txt|docx)$/i.test(selected))throw new Error('TXTまたはDOCXを選択してください。');state[kind]=selected;$(kind+'Name').textContent=selected.split(/[\\/]/).pop();$(kind+'Name').hidden=false;if(kind==='script')state.scriptText='';}catch(e){error(e.message);}}
$('script').onclick=()=>pick('script');
$('timeline').onclick=async()=>{try{const result=JSON.parse(await call('Kotoba.selectTimeline()'));if(result.error)throw new Error(result.error);state.timeline=result;$('timelineName').textContent=result.name;$('timelineName').hidden=false;}catch(e){error(e.message);}};
$('paste').onclick=()=>{$('scriptText').value=state.scriptText;show('pasteEditor');$('scriptText').focus();};
$('pasteCancel').onclick=()=>show('inputs');
$('pasteUse').onclick=()=>{const text=$('scriptText').value.trim();if(!text){error('原稿を入力してください。');return;}state.scriptText=text;state.script='';$('scriptName').textContent='貼り付けた原稿 · '+Array.from(text).length+'文字';$('scriptName').hidden=false;show('inputs');};
$('generate').onclick=()=>{if(!state.timeline||(!state.script&&!state.scriptText)){error('タイムラインと原稿を選択してください。');return;}show('settings');};
$('back').onclick=()=>show('inputs');$('again').onclick=()=>show('inputs');
$('start').onclick=async()=>{
 if(state.busy)return;
 if(!fs||!host){error('Premiereのパネルで開いてください。');return;}
 if(!state.python||!fs.existsSync(state.python)){error('初期設定が完了していません。プラグインを再セットアップしてください。');return;}
 const settings={lines:Number($('lines').value),columns:Number($('columns').value),close_gaps:$('closeGaps').checked,long_gap:Number($('longGap').value)};
 if(![1,2,3].includes(settings.lines)||!Number.isInteger(settings.columns)||settings.columns<8||settings.columns>60||settings.long_gap<.1||settings.long_gap>10){error('文字数と間隔の設定を確認してください。');return;}
 try{
  const active=JSON.parse(await call('Kotoba.selectTimeline()'));
  if(active.error)throw new Error(active.error);
  if(!state.timeline||active.sequenceID!==state.timeline.sequenceID)throw new Error('タイムラインが変わりました。選択し直してください。');
  state.busy=true;show('progress');$('status').textContent='準備しています…';
  const temp=fs.mkdtempSync(path.join(node('os').tmpdir(),'kotoba-'));
  $('status').textContent='タイムラインの音声を準備しています…';
  const audioPath=path.join(temp,'timeline.aif');
  const audioResult=JSON.parse(await call('Kotoba.exportTimelineAudio('+JSON.stringify(state.timeline.sequenceID)+','+JSON.stringify(audioPath)+','+JSON.stringify(path.join(root,'presets','audio-48k.epr'))+')'));
  if(audioResult.error)throw new Error(audioResult.error);
  if(!fs.existsSync(audioPath)||fs.statSync(audioPath).size<128)throw new Error('音声を書き出せませんでした。');
  let scriptPath=state.script;if(state.scriptText){scriptPath=path.join(temp,'script.txt');fs.writeFileSync(scriptPath,state.scriptText,'utf8');}
  const resultDir=path.join(temp,'result');const job={audio:audioPath,script:scriptPath,settings,result_dir:resultDir,model_dir:state.model_dir||path.join(root,'runtime','models')};
  fs.writeFileSync(path.join(temp,'job.json'),JSON.stringify(job));
  await new Promise((resolve,reject)=>{
   const proc=cp.spawn(state.python,[path.join(root,'engine','run.py'),path.join(temp,'job.json')],{shell:false,env:Object.assign({},process.env,{PYTHONUNBUFFERED:'1'})});
   let log='';proc.stdout.on('data',d=>{const t=d.toString().trim().split('\n').filter(x=>/[ぁ-んァ-ヶ一-龠]/.test(x));if(t.length)$('status').textContent=t[t.length-1];});
   proc.stderr.on('data',d=>{log+=d.toString();});proc.on('error',()=>reject(new Error('実行環境を起動できませんでした。')));
   proc.on('close',code=>{fs.writeFileSync(path.join(temp,'engine.log'),log);code===0?resolve():reject(new Error('字幕を生成できませんでした。文字数を増やすか、入力と動作環境を確認してください。記録: '+temp));});
  });
  const result=JSON.parse(fs.readFileSync(path.join(resultDir,'result.json'),'utf8'));
   $('status').textContent='タイムラインに字幕を配置しています…';
   const library=path.join(node('os').homedir(),'Documents','text-to-sub','字幕');
   fs.mkdirSync(library,{recursive:true});
   const destination=path.join(library,path.basename(temp)+'.srt');
   fs.copyFileSync(path.join(resultDir,'字幕.srt'),destination);
   const response=JSON.parse(await call('Kotoba.insertCaptions('+JSON.stringify(state.timeline.sequenceID)+','+JSON.stringify(destination)+')'));
   if(response.error)throw new Error(response.error+' SRT: '+destination);
  show('done');$('summary').textContent=result.cues.length+'件の字幕をタイムラインに配置しました。';
  if(result.warnings.length)error(result.warnings.join('\n'));
 }catch(e){show('settings');error(e.message);}finally{state.busy=false;}
};
})();
