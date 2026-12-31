// Minimal DOM adapter for offline interaction checks. This does not test browser layout.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync('index.html','utf8');
const source=html.match(/<script>([\s\S]*?)<\/script>/)[1];
const original=JSON.parse(fs.readFileSync('data.json','utf8'));
function setup(data){
 class Element{
  constructor(){this.children=[];this.attributes={};this.className='';this.innerHTML='';this.textContent='';this.hidden=false;this.classList={add:c=>this.className+=' '+c}}
  append(e){this.children.push(e)}replaceChildren(){this.children=[];this.innerHTML=''}setAttribute(k,v){this.attributes[k]=String(v)}focus(){this.focused=true}
 }
 const elements={};const get=id=>elements[id]??=new Element();get('page-data').textContent=JSON.stringify(data);
 const context=vm.createContext({document:{getElementById:get,createElement:()=>new Element()},window:{print:()=>{}},console});
 vm.runInContext(source,context);
 const all=()=>{const result=[];function walk(e){result.push(e);e.children.forEach(walk)}walk(get('calendar-content'));return result};
 return {get,all,context};
}
let {get,all}=setup(original);
assert.equal(get('month').textContent,'December 2026');
assert.equal(all().filter(e=>e.className.split(' ').includes('day')&&!e.className.includes('empty')).length,31);
get('state').onchange({target:{value:'SA'}});
let events=all().filter(e=>e.className.startsWith('event '));assert.equal(events.length,5);
assert(events.some(e=>e.innerHTML.includes('7 pm')));
events[0].onclick();assert.equal(get('details').hidden,false);assert(get('details').focused);
get('next').onclick();assert.equal(get('month').textContent,'January 2027');assert.equal(get('next').disabled,true);
get('list-view').onclick();assert.equal((all().map(e=>e.innerHTML).join('').match(/class="list-row"/g)||[]).length,1);
get('reset').onclick();get('prev').onclick();get('prev').onclick();assert.equal(get('prev').disabled,true);
assert(all().some(e=>e.innerHTML.includes('No holidays listed')));
get('state').onchange({target:{value:'TAS'}});assert(all().some(e=>e.innerHTML.includes('including Hobart')));
get('state').onchange({target:{value:'VIC'}});get('next').onclick();assert(all().some(e=>e.innerHTML.includes('different date')));
const unavailable=structuredClone(original);unavailable.sources.forEach(s=>{s.usable=false;s.http_code='503'});
({get,all}=setup(unavailable));assert(get('source-rows').innerHTML.includes('source unavailable (HTTP 503)'));assert.equal(all().filter(e=>e.className.startsWith('event ')).length,0);assert.equal(get('payroll-link').hidden,true);
assert.equal(get('payroll-note').textContent,'source unavailable (HTTP 503)');
console.log('PASS: DOM-adapter interaction checks (browser layout not tested)');
