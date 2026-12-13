"use strict";
const assert=require("node:assert/strict"),M=require("./model.js"),d=require("./demo.json");
M.validate(d);
assert.equal(d.cells.length,48);
assert.equal(d.cells.reduce((s,c)=>s+c.records.length,0),384);
const approx=(a,b)=>assert.ok(Math.abs(a-b)<1e-12);
approx(M.posterior(.35,d.groups,[]),.35);
approx(M.posterior(.35,d.groups,[{group:"GNSS",state:null,reliability:.9}]),.35);
const positive={group:"GNSS",state:1,reliability:.9};
assert.ok(M.posterior(.35,d.groups,[positive,positive],"dependent")<M.posterior(.35,d.groups,[positive,positive],"independent"));
for(const c of d.cells){approx(M.at(d,c,0,"dependent").p,d.prior);for(const t of [30,60,120,240])for(const mode of ["dependent","independent"]){let a=M.at(d,c,t,mode);assert.ok(Number.isFinite(a.p)&&a.p>=0&&a.p<=1);assert.ok(a.records.every(r=>r.capture_min<=t));}assert.equal(M.ellipse(c,c.records[0]).length,61)}
let bad=JSON.parse(JSON.stringify(d));bad.cells[0].records[0].capture_min=-1;assert.throws(()=>M.validate(bad));bad=JSON.parse(JSON.stringify(d));bad.cells[0].size_m=10;assert.throws(()=>M.validate(bad));bad=JSON.parse(JSON.stringify(d));bad.groups[0].p0=0;assert.throws(()=>M.validate(bad));
console.log("PASS: schema, 48 cells / 384 records, prior, missing data, dependent reports, time filter, finite probabilities, ellipse, invalid import.");
