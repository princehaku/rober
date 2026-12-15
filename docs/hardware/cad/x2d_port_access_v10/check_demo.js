// 直接执行交付HTML内的脚本，检查往返、暂停、滑块和图签状态。
// 不使用浏览器网络，也不把DOM桩验证当作真实鼠标或视觉验收。
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync(__dirname+'/demo.html','utf8');
const elements={},get=id=>elements[id]??=( {value:0,src:'',textContent:''} );
let tick;
// 最小DOM仅提供页面实际用到的接口，计时器由校核逐步推进。
const ctx=vm.createContext({document:{getElementById:get},setInterval:fn=>tick=fn});
vm.runInContext(html.match(/<script>([\s\S]*?)<\/script>/)[1],ctx);
const state=code=>vm.runInContext(code,ctx);
// 验证末帧逐帧倒放，避免从8瞬移0造成插拔演示断裂。
assert.equal(state('n'),0);
for(let i=0;i<8;i++)tick();
assert.equal(state('n'),8);assert.equal(state('direction'),-1);
tick();assert.equal(state('n'),7);assert.match(get('caption').textContent,/拔出Micro-HDMI/);
// 手动选帧后暂停，恢复播放沿当前方向继续。
get('step').oninput({target:{value:'2'}});tick();assert.equal(state('n'),2);
get('play').onclick();tick();assert.equal(state('n'),1);
// 四个独立图签均暂停动画；播放键可返回插拔页。
for(const mode of ['whole','vehicle','tool','drawer']){
  get('view_'+mode).onclick();const src=get('cad').src;tick();
  assert.equal(state('mode'),mode);assert.equal(state('running'),false);assert.equal(get('cad').src,src);
  assert.equal(src,state('views.'+mode+'.image'));
}
get('play').onclick();assert.equal(state('mode'),'motion');assert.equal(state('running'),true);
// 所有帧与视图直接嵌入PNG字节，离线打开不会请求图片服务器。
assert.equal(state('frames.length'),9);
for(const s of state('[...frames,...Object.values(views).map(v=>v.image)]')){
  assert(s.startsWith('data:image/png;base64,'));
  assert.equal(Buffer.from(s.split(',')[1],'base64').subarray(1,4).toString(),'PNG');
}
assert(!/<(?:script|img)[^>]+(?:src)=["']https?:/i.test(html));
console.log('PASS actual HTML script: ping-pong, captions, pause/resume, slider, 5 tabs, 13 embedded PNGs');
