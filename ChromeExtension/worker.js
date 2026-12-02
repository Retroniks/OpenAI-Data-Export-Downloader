const HOST='de.retroniks.openai_export';
function valid(m){return m&&m.type==='finalize'&&typeof m.name==='string'&&/^[A-Za-z0-9][A-Za-z0-9._-]{0,219}\.zip$/.test(m.name)&&typeof m.nonce==='string'&&/^[a-f0-9]{32}$/.test(m.nonce);}
function validProbe(m){if(!m||m.type!=='validate'||typeof m.name!=='string'||!/^[A-Za-z0-9][A-Za-z0-9._-]{0,219}\.zip$/.test(m.name)||!Number.isSafeInteger(m.total)||m.total<1||!['direct','same-origin'].includes(m.route)||!Array.isArray(m.samples))return false;const n=Math.min(65536,m.total),a=[...new Set([0,Math.floor((m.total-n)/2),m.total-n])];return m.samples.length===a.length&&m.samples.every((x,i)=>x&&x.offset===a[i]&&x.length===n&&typeof x.sha256==='string'&&/^[a-f0-9]{64}$/.test(x.sha256));}
function validPreflight(m){return m&&m.type==='preflight'&&Object.keys(m).length===4&&valid({type:'finalize',name:m.name,nonce:m.nonce})&&Number.isSafeInteger(m.total)&&m.total>0;}
if(typeof chrome!=='undefined'){
 chrome.action.onClicked.addListener(async tab=>{
  if(!tab.id||!tab.url||new URL(tab.url).origin!=='https://chatgpt.com'){chrome.action.setBadgeText({text:'TAB'});return;}
  try{await chrome.scripting.executeScript({target:{tabId:tab.id},files:['ui.js','download.js','link.js','validation.js','entry.js']});await chrome.action.setBadgeText({text:''});}catch(_){await chrome.action.setBadgeText({text:'ERR'});}
 });
 chrome.runtime.onConnect.addListener(port=>{
  if(port.name!=='export-finalize'||!port.sender?.tab||!port.sender.url||new URL(port.sender.url).origin!=='https://chatgpt.com'){port.disconnect();return;}
  let native=null;
  port.onMessage.addListener(m=>{
   if(native||!(valid(m)||validProbe(m)||validPreflight(m))){port.postMessage({type:'result',ok:false,message:'INVALID_REQUEST'});return;}
   try{native=chrome.runtime.connectNative(HOST);native.onMessage.addListener(x=>{try{port.postMessage(x);}catch(_){}});native.onDisconnect.addListener(()=>{const e=chrome.runtime.lastError;if(e)try{port.postMessage({type:'result',ok:false,message:'Native Host nicht erreichbar; Teile bleiben erhalten.'});}catch(_){};});native.postMessage(m.type==='preflight'?{type:'preflight',name:m.name,nonce:m.nonce,total:m.total}:m.type==='validate'?{type:'validate',name:m.name,total:m.total,samples:m.samples,route:m.route}:{name:m.name,nonce:m.nonce});}catch(_){port.postMessage({type:'result',ok:false,message:'NATIVE_HOST_UNAVAILABLE'});}
  });
  // Finalization is allowed to finish if the content panel is closed.
 });
}
if(typeof module!=='undefined')module.exports={valid,validProbe,validPreflight};
