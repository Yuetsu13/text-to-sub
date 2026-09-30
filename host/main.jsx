#include "json2.js"
var Kotoba = {};
Kotoba.pick = function(kind) {
    var labels={script:'文書を読み込む'};
    var f=File.openDialog(labels[kind]);return f?encodeURIComponent(f.fsName):'';
};
Kotoba.selectTimeline=function(){
 try{
  var seq=app.project.activeSequence;
  if(!seq)throw Error('タイムラインを開いてください。');
  return JSON.stringify({sequenceID:seq.sequenceID,name:seq.name});
 }catch(e){return JSON.stringify({error:e.message});}
};
Kotoba.exportTimelineAudio=function(sequenceID,outputPath){
 try{
  var seq=app.project.activeSequence;
  if(!seq||seq.sequenceID!==sequenceID)throw Error('タイムラインが変わりました。選択し直してください。');
  var preset=File('/Applications/Adobe Premiere Pro 2026/Adobe Premiere Pro 2026.app/Contents/CEP/extensions/com.adobe.frameio/presets/fio-aiff.epr');
  if(!preset.exists)throw Error('音声書き出しプリセットが見つかりません。');
  var result=seq.exportAsMediaDirect(outputPath,preset.fsName,app.encoder.ENCODE_ENTIRE);
  // Export return values differ across Premiere versions; validate the fresh output instead.
  var output=File(outputPath);
  if(!output.exists||output.length<128)throw Error('音声ファイルが生成されませんでした。');
  var meta={path:outputPath,sequenceID:sequenceID,exportResult:String(result),sequenceEndTicks:String(seq.end),inPoint:seq.getInPoint(),outPoint:seq.getOutPoint()};
  var log=File(outputPath+'.json');log.encoding='UTF-8';if(log.open('w')){log.write(JSON.stringify(meta));log.close();}
  return JSON.stringify(meta);
 }catch(e){return JSON.stringify({error:e.message});}
};

Kotoba.insertCaptions=function(sequenceID,srtPath){
 try{
  var project=app.project,seq=project.activeSequence;
  if(!seq||seq.sequenceID!==sequenceID)throw Error('タイムラインが変わりました。選択し直してください。');
  if(!File(srtPath).exists)throw Error('字幕ファイルが見つかりません。');
  var bin=project.rootItem.createBin('Text to Sub'),before=bin.children.numItems;
  if(!project.importFiles([srtPath],true,bin,false))throw Error('字幕を読み込めませんでした。');
  if(bin.children.numItems<=before)throw Error('読み込んだ字幕が見つかりません。');
  var item=bin.children[bin.children.numItems-1];
  if(!seq.createCaptionTrack(item,0))throw Error('字幕トラックを作成できませんでした。');
  return JSON.stringify({ok:true});
 }catch(e){return JSON.stringify({error:e.message});}
};
