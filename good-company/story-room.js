/* story-room: the storyteller stands in the visitor's own room, over the camera, while the story plays. 2026-12-29.
   Dr. O: "she has an augmented reality. And I think that would be cool if you let the visitor pull up her augmented reality while they listen to it."
   Used by story-corner.html. The figure is the one ar.html shows, from the same two videos, put one above the other in one small file by tools/make-story-room-clip.sh.
   - The camera starts only when StoryRoom.on is called from a tap, and the browser asks. The picture goes to a <video> on this screen and nowhere else: it is not kept, drawn, or sent.
   - It never touches the story's sound, so the story goes on without a break whatever the camera does.
   - Nobody talks live here, so it uses no minutes.
   NOT TRIED on a real phone. */
(function(){
  var VS='attribute vec2 p; varying vec2 u; void main(){ u=p*.5+.5; gl_Position=vec4(p,0.,1.); }';
  /* The color picture is the top half of the clip and its cutout, white where the figure is, the bottom half. glow: a soft pale light around a ghost, as on ar.html. */
  var FS='precision mediump float; varying vec2 u; uniform sampler2D t; uniform float glow; uniform vec2 px;'
    +'float cut(vec2 q){ q=clamp(q,vec2(.002),vec2(.998)); return smoothstep(.04,.96,texture2D(t,vec2(q.x,q.y*.5)).r); }'
    +'void main(){ vec2 q=clamp(u,vec2(.002),vec2(.998)); vec3 c=texture2D(t,vec2(q.x,.5+q.y*.5)).rgb; float a=cut(u), g=0.;'
    +'if(glow>0.){ for(int i=0;i<12;i++){ float r=float(i)*.5236; vec2 d=vec2(cos(r),sin(r))*px; g+=cut(u+d*7.)*1.5+cut(u+d*16.); } g=g/30.*glow; }'
    +'gl_FragColor=vec4(c*a+vec3(.88,.94,1.)*g*(1.-a),a+g*(1.-a)); }';
  var W0=0, R=null;                                    // what is on now
  function build(canvas){
    var g=canvas.getContext('webgl',{ alpha:true, premultipliedAlpha:true, antialias:false }); if(!g) return null;
    function sh(k,s){ var o=g.createShader(k); g.shaderSource(o,s); g.compileShader(o); return o; }
    var p=g.createProgram(); g.attachShader(p,sh(g.VERTEX_SHADER,VS)); g.attachShader(p,sh(g.FRAGMENT_SHADER,FS)); g.linkProgram(p); if(!g.getProgramParameter(p,g.LINK_STATUS)) return null; g.useProgram(p);
    g.bindBuffer(g.ARRAY_BUFFER,g.createBuffer()); g.bufferData(g.ARRAY_BUFFER,new Float32Array([-1,-1,1,-1,-1,1,1,1]),g.STATIC_DRAW); var a=g.getAttribLocation(p,'p'); g.enableVertexAttribArray(a); g.vertexAttribPointer(a,2,g.FLOAT,false,0,0);
    g.bindTexture(g.TEXTURE_2D,g.createTexture()); [[g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE],[g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE],[g.TEXTURE_MIN_FILTER,g.LINEAR],[g.TEXTURE_MAG_FILTER,g.LINEAR]].forEach(function(x){ g.texParameteri(g.TEXTURE_2D,x[0],x[1]); });
    g.pixelStorei(g.UNPACK_FLIP_Y_WEBGL,true);
    return { size:function(w,h){ canvas.width=w; canvas.height=h; g.viewport(0,0,w,h); g.uniform2f(g.getUniformLocation(p,'px'),1/w,1/h); },
             glow:function(v){ g.uniform1f(g.getUniformLocation(p,'glow'),v); },
             draw:function(v){ g.texImage2D(g.TEXTURE_2D,0,g.RGB,g.RGB,g.UNSIGNED_BYTE,v); g.drawArrays(g.TRIANGLE_STRIP,0,4); } };
  }
  function ask(){ return navigator.mediaDevices.getUserMedia({ video:{ facingMode:{ ideal:'environment' } }, audio:false }); }
  function can(){ return !!(navigator.mediaDevices&&navigator.mediaDevices.getUserMedia&&window.WebGLRenderingContext); }

  /* host: an empty box that fills the picture. cfg: { clip, glow } from stories.json; floor(): how much of the bottom the words and buttons take. Resolves when the figure is standing there; rejects if there is no camera, a no, or the figure won't draw. */
  function on(host,cfg){
    off(); var me=R={ host:host, dead:false, floor:cfg.floor };
    host.innerHTML=''; var cam=document.createElement('video'), cv=document.createElement('canvas'), clip=document.createElement('video');
    cam.className='cam'; cam.muted=true; cam.autoplay=true; cam.playsInline=true; cam.setAttribute('playsinline',''); cv.className='fig'; cv.setAttribute('role','img'); cv.setAttribute('aria-label',(cfg.name||'The storyteller')+', standing in your room');
    clip.muted=true; clip.loop=true; clip.playsInline=true; clip.setAttribute('playsinline',''); clip.preload='auto';
    me.cam=cam; me.cv=cv; me.clip=clip;
    return ask().then(function(s){
      if(me.dead){ s.getTracks().forEach(function(t){ t.stop(); }); throw new Error('closed'); }
      me.stream=s; cam.srcObject=s; cam.play().catch(function(){}); clip.src=cfg.clip;
      return new Promise(function(ok,no){ clip.addEventListener('loadeddata',ok,{ once:true }); clip.addEventListener('error',function(){ no(new Error('clip')); },{ once:true }); setTimeout(function(){ no(new Error('slow')); },20000); clip.play().catch(function(){}); });
    }).then(function(){
      if(me.dead) throw new Error('closed');
      var pen=me.pen=build(cv); if(!pen) throw new Error('webgl');
      me.w=clip.videoWidth; me.h=clip.videoHeight/2; pen.size(me.w,me.h); pen.glow(cfg.glow?.62:0);
      host.appendChild(cam); host.appendChild(cv); if(cfg.show) cfg.show(); W0=host.clientWidth; place(me); hands(me);
      clip.play().catch(function(){});
      (function step(){ if(me.dead) return; if(!document.hidden&&clip.readyState>=2){ if(clip.paused) clip.play().catch(function(){}); pen.draw(clip); } if(clip.requestVideoFrameCallback&&!clip.paused&&!document.hidden) clip.requestVideoFrameCallback(step); else setTimeout(step,80); })();
      awake(me);
    }).catch(function(e){ if(R===me) off(); throw e; });
  }
  function off(){ var me=R; if(!me) return; R=null; me.dead=true; if(me.stream) me.stream.getTracks().forEach(function(t){ t.stop(); }); me.cam.srcObject=null; me.clip.pause(); me.clip.removeAttribute('src'); me.clip.load(); if(me.lock) me.lock.release().catch(function(){}); me.host.innerHTML=''; }
  function awake(me){ if(navigator.wakeLock) navigator.wakeLock.request('screen').then(function(l){ if(me.dead) l.release(); else me.lock=l; }).catch(function(){}); }

  /* Where the figure stands: feet near the bottom of the picture, as tall as fits well. Then a finger drags, two fingers or the wheel resize. */
  function place(me){ var W=me.host.clientWidth, H=me.host.clientHeight-(me.floor?me.floor():0); me.k=Math.min(H*.9/me.h, W*1.35/me.w); me.x=W/2; me.y=H; put(me); }
  function put(me){ var W=me.host.clientWidth, H=me.host.clientHeight, w=me.w*me.k, h=me.h*me.k; me.x=Math.max(0,Math.min(W,me.x)); me.y=Math.max(h*.3,Math.min(H+h*.6,me.y)); me.cv.style.width=w+'px'; me.cv.style.height=h+'px'; me.cv.style.left=(me.x-w/2)+'px'; me.cv.style.top=(me.y-h)+'px'; }
  function size(me,by){ var H=me.host.clientHeight; me.k=Math.max(H*.25/me.h,Math.min(H*2.2/me.h,me.k*by)); put(me); }
  function hands(me){
    var at={}, gap=0; function ids(){ return Object.keys(at); }
    function far(){ var i=ids(); return Math.hypot(at[i[0]].x-at[i[1]].x,at[i[0]].y-at[i[1]].y); }
    me.host.onpointerdown=function(e){ at[e.pointerId]={ x:e.clientX, y:e.clientY }; try{ me.host.setPointerCapture(e.pointerId); }catch(_){} if(ids().length===2) gap=far(); };
    me.host.onpointermove=function(e){ var o=at[e.pointerId]; if(!o) return; var dx=e.clientX-o.x, dy=e.clientY-o.y; o.x=e.clientX; o.y=e.clientY; if(ids().length===2){ var g=far(); if(gap>0) size(me,g/gap); gap=g; } else if(ids().length===1){ me.x+=dx; me.y+=dy; put(me); } };
    me.host.onpointerup=me.host.onpointercancel=function(e){ delete at[e.pointerId]; gap=0; };
    me.host.onwheel=function(e){ e.preventDefault(); size(me,e.deltaY<0?1.06:.94); };
  }
  /* A folding phone opens or turns: stand the figure again to fit. */
  window.addEventListener('resize',function(){ if(!R||!R.pen) return; var w=R.host.clientWidth; if(Math.abs(w-W0)>40) place(R); else put(R); W0=w; });
  /* Out of sight, the camera is given back; in sight again, it is asked for again. */
  document.addEventListener('visibilitychange',function(){
    var me=R; if(!me||!me.pen) return;
    if(document.hidden){ if(me.stream) me.stream.getTracks().forEach(function(t){ t.stop(); }); me.stream=null; }
    else if(!me.stream) ask().then(function(s){ if(me.dead||document.hidden) return s.getTracks().forEach(function(t){ t.stop(); }); me.stream=s; me.cam.srcObject=s; awake(me); }).catch(function(){});
  });
  window.addEventListener('pagehide',off);
  window.StoryRoom={ can:can, on:on, off:off, isOn:function(){ return !!(R&&R.pen); } };
})();
