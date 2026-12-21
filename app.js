'use strict';
var A=[],M={},ctx=null,buf={},timer=null;
var grid=document.getElementById('grid'),ov=document.getElementById('ov'),big=document.getElementById('big'),nm=document.getElementById('nm');
function ac(){try{if(!ctx)ctx=new (window.AudioContext||window.webkitAudioContext)();if(ctx.state==='suspended')ctx.resume();}catch(e){}return ctx;}
function art(a){
  var p=M[a.id]&&M[a.id].photo;
  if(!p)return a.e;
  var i=new Image();i.alt=a.name;i.draggable=false;i.src=p;
  i.onerror=function(){var s=i.parentNode;if(s)s.textContent=a.e;};
  return i;
}
function put(el,a){el.textContent='';var x=art(a);if(typeof x==='string')el.textContent=x;else el.appendChild(x);}
function synth(parts){
  var c=ac();if(!c)return;
  parts.forEach(function(p){
    var type=p[0],f=p[1],d=p[2],t0=c.currentTime+p[3],vib=p[4],vd=p[5],filt=p[6];
    var o=c.createOscillator(),g=c.createGain(),n=f.length;o.type=type;
    o.frequency.setValueAtTime(f[0],t0);
    for(var i=1;i<n;i++)o.frequency.linearRampToValueAtTime(f[i],t0+d*i/(n-1));
    g.gain.setValueAtTime(0,t0);g.gain.linearRampToValueAtTime(.18,t0+.08);g.gain.linearRampToValueAtTime(0,t0+d);
    if(filt){var fl=c.createBiquadFilter();fl.type='lowpass';fl.frequency.value=filt;o.connect(fl);fl.connect(g);}else o.connect(g);
    if(vib){var l=c.createOscillator(),lg=c.createGain();l.frequency.value=vib;lg.gain.value=vd;l.connect(lg);lg.connect(o.frequency);l.start(t0);l.stop(t0+d+.05);}
    g.connect(c.destination);o.start(t0);o.stop(t0+d+.05);
  });
}
async function play(a){
  var c=ac(),f=M[a.id]&&M[a.id].sound;
  if(c&&f){
    try{
      if(!buf[a.id])buf[a.id]=await c.decodeAudioData(await (await fetch(f)).arrayBuffer());
      var s=c.createBufferSource(),g=c.createGain(),t=c.currentTime;
      s.buffer=buf[a.id];g.gain.setValueAtTime(.9,t);g.gain.setValueAtTime(.9,t+3);g.gain.linearRampToValueAtTime(0,t+4);
      s.connect(g);g.connect(c.destination);s.start();s.stop(t+4.05);return;
    }catch(e){}
  }
  synth(a.s);
}
function say(txt){try{var s=window.speechSynthesis;if(!s)return;s.cancel();var u=new SpeechSynthesisUtterance(txt);u.rate=.8;u.pitch=1.3;u.volume=.8;setTimeout(function(){s.speak(u)},1800);}catch(e){}}
function openA(a){
  clearTimeout(timer);
  big.className='big';big.style.background=a.c;put(big,a);nm.textContent=a.name;
  ov.className='overlay';void ov.offsetWidth;ov.className='overlay show';void big.offsetWidth;big.className='big go';
  play(a);say(a.name);timer=setTimeout(closeA,5000);
}
function closeA(){clearTimeout(timer);ov.className='overlay';try{speechSynthesis.cancel();}catch(e){}}
ov.addEventListener('click',closeA);
async function init(){
  A=await (await fetch('animals.json')).json();
  try{M=await (await fetch('media/manifest.json')).json();}catch(e){}
  A.forEach(function(a){
    var b=document.createElement('button');b.className='tile';b.style.background=a.c;b.setAttribute('aria-label',a.name);
    var s=document.createElement('span');s.className='face';put(s,a);b.appendChild(s);
    if(M[a.id]&&M[a.id].photo)s.style.animation='none';
    b.addEventListener('click',function(){openA(a);});grid.appendChild(b);
  });
  if('serviceWorker' in navigator)navigator.serviceWorker.register('sw.js').catch(function(){});
}
init();
