// Deterministic JS event/DOM-work contract, not a browser or paint benchmark.
// The Python test supplies the actual embedded workspace script plus its roster.
const fs = require("node:fs");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const {performance} = require("node:perf_hooks");
const {script, rows} = JSON.parse(fs.readFileSync(0, "utf8"));
let roleWrites = 0;
function element(value = "", roleState = false) {
  return {
    value, hidden:false, checked:true, open:false, dataset:{}, handlers:{}, text:"",
    get textContent(){return this.text;},
    set textContent(text){if(roleState) roleWrites++; this.text=String(text);},
    addEventListener(event, handle){this.handlers[event]=handle;},
    dispatch(event){this.handlers[event]?.({target:this});},
  };
}
const nodes = new Map();
function id(name) {
  if (!nodes.has(name)) nodes.set(name,element());
  return nodes.get(name);
}
Object.entries({cap:"",words:"120",rounds:"1",filter:"all",search:""}).forEach(([k,v])=>id(k).value=v);
const seats = rows.map(([name,scope],index)=>{
  const item = element(), variants = {input:element(name),".state":element("",true),".role-search":element()};
  variants[".role-search"].textContent = name+" "+scope;
  item.dataset.order=index;
  item.querySelector = selector=>variants[selector];
  return item;
});
const groups = Array.from({length:10},(_,index)=>{
  const group = element(), count = element(), members=seats.filter((_,i)=>i%10===index);
  group.querySelector = ()=>count;
  group.querySelectorAll = selector=>selector===".seat"?members:[];
  return group;
});
const document = {getElementById:id, documentElement:{lang:"en"}, querySelectorAll:selector=>
  selector===".seat"?seats:selector==="[data-team]"?groups:[]};
vm.runInNewContext(script,{document});
function input(field,value,event="input"){id(field).value=String(value);id(field).dispatch(event);}
const preview=()=>JSON.parse(id("preview").value);
assert.equal(Number(id("enabled").textContent),rows.length);
roleWrites=0;
input("cap",3);
assert.equal(preview().max_participants,3);
const budgetWrites=roleWrites;
roleWrites=0;
input("search","database");
assert.ok(seats.some(x=>x.hidden) && seats.some(x=>!x.hidden));
assert.equal(preview().max_participants,3);
const searchWrites=roleWrites;
roleWrites=0;
const check=seats.find(x=>!x.hidden).querySelector("input");
check.checked=false;
check.dispatch("change");
assert.deepEqual(preview().disable,[check.value]);
const toggleWrites=roleWrites;
input("language","fa","change");
assert.equal(document.documentElement.dir,"rtl");
assert.ok(seats.some(x=>x.querySelector(".state").textContent.includes("غیرفعال")));
input("language","en","change");
input("cap","bad");
assert.equal(id("download").disabled,true);
input("cap",3);
assert.equal(id("download").disabled,false);
function time(action){
  for(let i=0;i<100;i++)action(i);
  const samples=[];
  for(let n=0;n<9;n++){
    const start=performance.now();
    for(let i=0;i<250;i++)action(i);
    samples.push((performance.now()-start)/250);
  }
  return samples.sort((a,b)=>a-b)[4];
}
const result = {budgetWrites,searchWrites,toggleWrites};
if (process.argv.includes("--timing")) {
  result.budgetMs=time(i=>input("cap",i%7+1));
  result.searchMs=time(i=>input("search",i%2?"database":"backend"));
}
console.log(JSON.stringify(result));
