'use strict';
// macOS system clipboard, called only by an explicit editing action. No shell or temporary files.
module.exports=function(cp){
 const options={encoding:'utf8',timeout:3000,maxBuffer:16*1024*1024,env:Object.assign({},process.env,{LANG:'en_US.UTF-8',LC_ALL:'en_US.UTF-8'})};
 return {
  readText:()=>cp.execFileSync('/usr/bin/pbpaste',['-Prefer','txt'],options),
  writeText:text=>cp.execFileSync('/usr/bin/pbcopy',[],Object.assign({},options,{input:text}))
 };
};
