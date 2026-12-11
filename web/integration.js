"use strict";
(()=>{
const el=id=>document.getElementById(id);
let candidate=null, matches=[], revision=0;
const labels={en:{discover:"Find saved print",match:"Find path",plan:"Build review plan",layer:"Layer index",x:"Measured X",y:"Measured Y",line:"Candidate line",result:"Read-only review",error:"Review unavailable; check saved job and connection."},fa:{discover:"یافتن چاپ ذخیره‌شده",match:"یافتن مسیر",plan:"ساخت طرح بررسی",layer:"شماره لایه از صفر",x:"X اندازه‌گیری‌شده",y:"Y اندازه‌گیری‌شده",line:"خط پیشنهادی",result:"بررسی فقط خواندنی",error:"اطلاعات بازیابی در دسترس نیست؛ اتصال و رکورد چاپ را بررسی کنید."}};
function translate(){const d=labels[el("language").value];document.querySelectorAll("[data-api]").forEach(n=>n.textContent=d[n.dataset.api]);}
async function request(path,params={}){const r=await fetch(path+"?"+new URLSearchParams(params),{cache:"no-store"});if(!r.ok)throw Error();return r.json();}
function clear(){candidate=null;matches=[];el("apiLayer").replaceChildren();el("apiLine").replaceChildren();el("apiMatch").disabled=true;el("apiPlan").disabled=true;}
function error(){clear();el("apiResult").textContent=labels[el("language").value].error;}
function option(select,value,label){const o=document.createElement("option");o.value=value;o.textContent=label;select.append(o);}
el("apiDiscover").onclick=async()=>{const v=++revision;clear();try{const d=await request("/api/discover");if(v!==revision)return;candidate=d;for(const p of [d.current,d.previous])if(p?.length)option(el("apiLayer"),p[0],p[0]+" / Z "+p[1]);el("apiResult").textContent=JSON.stringify(d,null,2);el("apiMatch").disabled=false;}catch{if(v===revision)error();}};
function params(){if(!candidate||!el("apiX").value||!el("apiY").value)throw Error();return {layer:el("apiLayer").value,x:el("apiX").value,y:el("apiY").value};}
function invalidate(){revision++;matches=[];el("apiLine").replaceChildren();el("apiPlan").disabled=true;}
for(const id of ["apiX","apiY","apiLayer"])el(id).addEventListener("input",invalidate);
el("apiMatch").onclick=async()=>{invalidate();const v=revision;try{const d=await request("/api/matches",params());if(v!==revision)return;matches=d.matches;for(const m of matches)option(el("apiLine"),m.line,m.line+" / "+m.fraction.toFixed(5)+" / "+m.distance.toFixed(3)+" mm");el("apiLine").selectedIndex=-1;el("apiResult").textContent=JSON.stringify(d,null,2);}catch{if(v===revision)error();}};
el("apiLine").onchange=()=>{el("apiPlan").disabled=el("apiLine").selectedIndex<0;};
el("apiPlan").onclick=async()=>{const v=++revision;try{const d=await request("/api/plan",{...params(),line:el("apiLine").value});if(v!==revision)return;if(!valid(d))throw Error();data=d;status="loaded";resetZ();render();el("apiResult").textContent=JSON.stringify(d,null,2);}catch{if(v===revision)error();}};
el("language").addEventListener("change",translate);translate();
})();
