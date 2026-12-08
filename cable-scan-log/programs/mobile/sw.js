/* Cable Scan Log Mobile v1.3 - offline cache. Cache name changes with each version so old copies are replaced. */
var CACHE='csl-mobile-v1.3';
var PAGE='Cable_Scan_Log_Mobile_v1.3.html';
var SHELL=[PAGE,'manifest.webmanifest','icon-180.png','icon-192.png','icon-512.png'];
self.addEventListener('install',function(e){
  e.waitUntil(caches.open(CACHE).then(function(c){return c.addAll(SHELL);}).then(function(){return self.skipWaiting();}));
});
self.addEventListener('activate',function(e){
  e.waitUntil(caches.keys().then(function(ks){
    return Promise.all(ks.filter(function(k){return k!==CACHE&&k.indexOf('csl-mobile-')===0;}).map(function(k){return caches.delete(k);}));
  }).then(function(){return self.clients.claim();}));
});
/* Templates: ask the network first so a changed template shows up, but give up after 6 seconds (weak signal) and use the copy kept on the phone. */
function templateFetch(r){
  var ctl=('AbortController' in self)?new AbortController():null;
  var t=setTimeout(function(){ if(ctl) ctl.abort(); },6000);
  return fetch(r.url,{cache:'no-cache',signal:ctl?ctl.signal:undefined}).then(function(res){
    clearTimeout(t);
    if(res&&res.ok){ var cp=res.clone(); caches.open(CACHE).then(function(c){ c.put(r.url,cp); }); }
    return res;
  }).catch(function(){
    clearTimeout(t);
    return caches.match(r.url).then(function(hit){ return hit||Response.error(); });
  });
}
self.addEventListener('fetch',function(e){
  var r=e.request;
  if(r.method!=='GET') return;
  if(new URL(r.url).pathname.indexOf('/templates/')!==-1){ e.respondWith(templateFetch(r)); return; }
  e.respondWith(caches.match(r,{ignoreSearch:true}).then(function(hit){
    if(hit) return hit;
    return fetch(r).catch(function(){
      return r.mode==='navigate'?caches.match(PAGE):Response.error();
    });
  }));
});
