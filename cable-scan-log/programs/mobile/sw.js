/* Cable Scan Log Mobile v1.0 - offline cache. Cache name changes with each version so old copies are replaced. */
var CACHE='csl-mobile-v1.0';
var PAGE='Cable_Scan_Log_Mobile_v1.0.html';
var SHELL=[PAGE,'manifest.webmanifest','icon-180.png','icon-192.png','icon-512.png'];
self.addEventListener('install',function(e){
  e.waitUntil(caches.open(CACHE).then(function(c){return c.addAll(SHELL);}).then(function(){return self.skipWaiting();}));
});
self.addEventListener('activate',function(e){
  e.waitUntil(caches.keys().then(function(ks){
    return Promise.all(ks.filter(function(k){return k!==CACHE&&k.indexOf('csl-mobile-')===0;}).map(function(k){return caches.delete(k);}));
  }).then(function(){return self.clients.claim();}));
});
self.addEventListener('fetch',function(e){
  var r=e.request;
  if(r.method!=='GET') return;
  e.respondWith(caches.match(r,{ignoreSearch:true}).then(function(hit){
    if(hit) return hit;
    return fetch(r).catch(function(){
      return r.mode==='navigate'?caches.match(PAGE):Response.error();
    });
  }));
});
