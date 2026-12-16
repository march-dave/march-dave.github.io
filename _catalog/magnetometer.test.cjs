const {test} = require('node:test');
const assert = require('node:assert/strict');
const {readFileSync} = require('node:fs');
const {join} = require('node:path');
const vm = require('node:vm');
const script = readFileSync(join(__dirname, '../apps/assets/magnetometer/guide.js'), 'utf8');

function open({lang='en', model=true, analytics=true}={}) {
  const fields = {};
  for (const key of ['angle','end','vector','change','degrees','difference','example','play']) {
    fields[key] = {
      value:'60', hidden:true,
      setAttribute(k, v) { this[k] = String(v); },
      addEventListener(event, fn) { this[event] = fn; }
    };
  }
  if (!model) delete fields.angle;
  fields.play.href='https://play.google.com/store/apps/details?id=com.magnetometerpro&hl='+lang;
  const document = {documentElement:{lang}, getElementById:id=>fields[id], querySelector:()=>fields.play};
  const events=[];
  const window=analytics ? {gtag:(...args)=>events.push(args)} : {};
  vm.runInNewContext(script,{window,document});
  return {fields,events};
}

test('equal field magnitudes give the vector difference as the angle changes',()=>{
  const {fields:f,events}=open();
  assert.equal(f.example.hidden,false);
  assert.equal(f.difference.textContent,'50 µT');
  for(const [angle,result] of [[0,'0'],[60,'50'],[90,'70.7'],[180,'100']]){
    f.angle.value=String(angle);
    f.angle.input();
    assert.equal(f.degrees.textContent,angle+'°');
    assert.equal(f.difference.textContent,result+' µT');
    assert.equal(f.vector.x2,f.end.cx);
    assert.equal(f.change.y2,f.end.cy);
    assert.ok(Math.abs(Math.hypot(280-f.end.cx,144-f.end.cy)/2.6-Number(result))<0.05);
  }
  assert.equal(events.length,0);
});

test('fractional microteslas use the selected locale',()=>{
  const {fields:f}=open({lang:'de'});
  f.angle.value='90';
  f.angle.input();
  assert.equal(f.difference.textContent,'70,7 µT');
});

test('Play click events work without the model and tolerate blocked analytics',()=>{
  const {fields:f,events}=open({model:false});
  f.play.auxclick({type:'auxclick',button:2});
  assert.equal(events.length,0);
  f.play.click({type:'click'});
  f.play.auxclick({type:'auxclick',button:1});
  assert.equal(events.length,2);
  assert.equal(events[0][1],'magnetometer_play_click');
  assert.equal(events[0][2].link_url,f.play.href);
  open({analytics:false}).fields.play.click({type:'click'});
});
