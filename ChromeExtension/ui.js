(()=>{
'use strict';
const css=`
:host{all:initial!important;position:fixed!important;inset:16px 16px auto auto!important;width:min(400px,calc(100vw - 32px))!important;max-height:calc(100vh - 32px)!important;z-index:2147483647!important;display:block!important;box-sizing:border-box!important;overflow:auto!important;border-radius:16px!important;box-shadow:0 12px 40px #0005!important;color-scheme:light dark!important}
*,*::before,*::after{box-sizing:border-box}
.surface{--bg:#fff;--fg:#20242a;--muted:#59616d;--line:#d7dbe2;--field:#f6f7f9;--accent:#225bc7;--accent-text:#fff;--focus:#3b82f6;display:grid;gap:14px;padding:20px;background:var(--bg);color:var(--fg);border:1px solid var(--line);border-radius:16px;font:14px/1.5 -apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;letter-spacing:normal;text-align:left;overflow-wrap:anywhere}
@media(prefers-color-scheme:dark){.surface{--bg:#202124;--fg:#f4f4f5;--muted:#b5bac5;--line:#464952;--field:#2b2d32;--accent:#8ab4f8;--accent-text:#102142;--focus:#8ab4f8}}
.header{display:flex;align-items:flex-start;justify-content:space-between;gap:12px}.eyebrow{font-size:11px;font-weight:650;letter-spacing:.08em;text-transform:uppercase;color:var(--muted)}h2{font:650 19px/1.25 -apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;margin:3px 0 0}.hint{margin:0;color:var(--muted);font-size:13px}.field{display:grid;gap:6px;min-width:0}label{font-weight:600;font-size:13px}input{width:100%;min-width:0;height:42px;padding:9px 11px;border:1px solid var(--line);border-radius:8px;background:var(--field);color:var(--fg);font:inherit}button{appearance:none;display:flex;align-items:center;justify-content:center;min-height:42px;width:100%;padding:10px 12px;border:1px solid var(--line);border-radius:8px;background:var(--field);color:var(--fg);font:600 14px/1.3 -apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;cursor:pointer;text-align:center;white-space:normal}button.primary{background:var(--accent);border-color:var(--accent);color:var(--accent-text)}button.close{width:32px;min-height:32px;padding:0;flex:none;font-size:23px;background:transparent}button:disabled{opacity:.52;cursor:default}button:not(:disabled):hover{filter:brightness(.93)}button:focus-visible,input:focus-visible{outline:2px solid var(--focus);outline-offset:2px}.actions{display:grid;gap:8px}.status{margin:0;white-space:pre-wrap;overflow-wrap:anywhere;color:var(--muted);font:12px/1.6 ui-monospace,SFMono-Regular,monospace}.status:empty{display:none}progress{appearance:auto;width:100%;height:12px;accent-color:var(--accent)}progress[hidden]{display:none}
`;
function makePanel(id,title,description){
 const host=document.createElement('div');host.id=id;
 const shadow=host.attachShadow({mode:'open'});const sheet=new CSSStyleSheet();sheet.replaceSync(css);shadow.adoptedStyleSheets=[sheet];
 const surface=document.createElement('section');surface.className='surface';surface.setAttribute('role','region');surface.setAttribute('aria-label',title);
 const header=document.createElement('div');header.className='header';const heading=document.createElement('div');const eyebrow=document.createElement('div');eyebrow.className='eyebrow';eyebrow.textContent='RETRONIKS';const h=document.createElement('h2');h.textContent=title;heading.append(eyebrow,h);header.append(heading);surface.append(header);
 const hint=document.createElement('p');hint.className='hint';hint.textContent=description;surface.append(hint);
 const actions=document.createElement('div');actions.className='actions';const out=document.createElement('p');out.className='status';out.setAttribute('role','status');out.setAttribute('aria-live','polite');
 const progress=document.createElement('progress');progress.max=100;progress.value=0;progress.hidden=true;progress.setAttribute('aria-label','Download-Fortschritt');
 surface.append(actions,progress,out);shadow.append(surface);document.body.append(host);
 return {host,surface,header,actions,out,progress};
}
function addButton(parent,text,kind=''){const b=document.createElement('button');b.type='button';b.textContent=text;b.className=kind;parent.append(b);return b;}
function updateProgress(progress,message){const m=/\|\s*(\d+(?:\.\d+)?)\s*%/.exec(message);if(m){progress.hidden=false;progress.value=Math.max(0,Math.min(100,Number(m[1])));}else if(message.startsWith('DOWNLOAD COMPLETE')){progress.hidden=false;progress.value=100;}}
globalThis.__export009UI={makePanel,addButton,updateProgress};
})();
