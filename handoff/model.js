/* v0.4: de-identified aggregate event scenarios only; no real threat inference. */
(function(root){
"use strict";
const valid=(v,m)=>{if(!v)throw new Error(m)}, finite=Number.isFinite;
function validate(d){
 valid(d&&d.version===1&&typeof d.synthetic==="boolean","version=1 та synthetic (boolean) обов'язкові");
 valid(finite(d.prior)&&d.prior>0&&d.prior<1,"prior має бути між 0 та 1");
 valid(Array.isArray(d.groups)&&d.groups.length>0&&d.groups.length<=30,"Потрібно 1–30 груп");
 const groups=new Map();
 for(const g of d.groups){valid(typeof g.id==="string"&&/^[A-Za-z0-9_-]{1,40}$/.test(g.id)&&!groups.has(g.id),"Некоректна або повторна група");valid([g.p0,g.p1].every(x=>finite(x)&&x>0&&x<1),"p0,p1 мають бути між 0 та 1");groups.set(g.id,g)}
 valid(Array.isArray(d.cells)&&d.cells.length>0&&d.cells.length<=1000,"Потрібно 1–1000 комірок");
 const ids=new Set();let total=0;
 for(const c of d.cells){valid(typeof c.id==="string"&&/^[A-Za-z0-9_-]{1,40}$/.test(c.id)&&!ids.has(c.id),"Некоректний або повторний ID комірки");ids.add(c.id);
 valid(finite(c.lat)&&Math.abs(c.lat)<=80&&finite(c.lon)&&Math.abs(c.lon)<=180,"Некоректні координати комірки");
 valid(finite(c.size_m)&&c.size_m>=1000&&c.size_m<=50000,"Розмір агрегованої комірки: 1000–50000 м");
 valid(Array.isArray(c.records)&&c.records.length<=100,"До 100 ознак на комірку");total+=c.records.length;
 const seen=new Set();
 for(const r of c.records){valid(typeof r.id==="string"&&/^[A-Za-z0-9_-]{1,40}$/.test(r.id)&&!seen.has(r.id),"Повторний або некоректний ID ознаки");seen.add(r.id);
 valid(groups.has(r.group),"Невідома група: "+r.group);valid(r.state===null||r.state===0||r.state===1,"state: 0, 1 або null");valid(finite(r.reliability)&&r.reliability>=.5&&r.reliability<1,"reliability: [0.5,1)");
 valid(finite(r.event_min)&&finite(r.capture_min)&&r.event_min>=0&&r.capture_min>=r.event_min&&r.capture_min<=1440,"Час: 0 <= event_min <= capture_min <= 1440");
 valid(finite(r.time_uncertainty_min)&&r.time_uncertainty_min>=0&&r.time_uncertainty_min<=1440,"Некоректна часова невизначеність");
 valid(finite(r.major_m)&&finite(r.minor_m)&&r.major_m>=r.minor_m&&r.minor_m>=500&&r.major_m<=50000,"Півосі невизначеності: 500–50000 м");
 }}
 valid(total<=30000,"Забагато записів");return d;
}
const logsum=(a,b)=>{let m=Math.max(a,b);return m+Math.log(Math.exp(a-m)+Math.exp(b-m))};
function posterior(prior,groups,records,mode="dependent"){
 let odds=Math.log(prior/(1-prior));
 for(const g of groups){const rr=records.filter(r=>r.group===g.id&&r.state!==null);if(!rr.length)continue;
 const logObs=(r,z)=>Math.log(r.state===z?r.reliability:1-r.reliability);
 function likelihood(h){const p=h?g.p1:g.p0;if(mode==="independent")return rr.reduce((v,r)=>v+logsum(Math.log(p)+logObs(r,1),Math.log1p(-p)+logObs(r,0)),0);
 return logsum(Math.log(p)+rr.reduce((v,r)=>v+logObs(r,1),0),Math.log1p(-p)+rr.reduce((v,r)=>v+logObs(r,0),0));}
 odds+=likelihood(1)-likelihood(0);
 }return odds>=0?1/(1+Math.exp(-odds)):Math.exp(odds)/(1+Math.exp(odds));
}
function at(d,c,t,mode){const records=c.records.filter(r=>r.capture_min<=t);return {records,p:posterior(d.prior,d.groups,records,mode),observed:records.filter(r=>r.state!==null).length}}
function bounds(c){const dy=c.size_m/2/111320,dx=dy/Math.cos(c.lat*Math.PI/180);return [[c.lat-dy,c.lon-dx],[c.lat+dy,c.lon+dx]]}
function ellipse(c,r){const points=[];for(let i=0;i<=60;i++){const a=i*Math.PI/30;points.push([c.lat+r.minor_m*Math.sin(a)/111320,c.lon+r.major_m*Math.cos(a)/(111320*Math.cos(c.lat*Math.PI/180))])}return points}
const api={validate,posterior,at,bounds,ellipse};if(typeof module!=="undefined"&&module.exports)module.exports=api;else root.EvidenceModel=api;
})(typeof globalThis!=="undefined"?globalThis:this);
