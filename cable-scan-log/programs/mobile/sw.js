/* Cable Scan Log Mobile - offline copy. The app lives at the fixed address (index.html), so this file is what brings a new version to a phone.
   tools/make_downloads.py keeps the two lines below in step with the newest app version and its content, so this file changes whenever the page does. */
var CACHE='csl-mobile-v1.3';
var BUILD='33184ff0';
var PAGE='index.html';
var SHELL=['./',PAGE,'manifest.webmanifest','icon-180.png','icon-192.png','icon-512.png'];
/* Ask the network for a fresh copy (not the browser's own cache, which can hold a page that is minutes old). */
function fresh(c,u){
  return fetch(new Request(u,{cache:'reload'})).then(function(res){
    if(!res.ok) throw new Error(u+' '+res.status);
    return c.put(u,res);
  });
}
self.addEventListener('install',function(e){
  e.waitUntil(caches.open(CACHE).then(function(c){
    /* the page must arrive, or this version is not installed and the phone keeps the one it has; the rest is best effort */
    return fresh(c,PAGE).then(function(){
      return Promise.all(SHELL.filter(function(u){return u!==PAGE;}).map(function(u){return fresh(c,u).catch(function(){});}));
    });
  }).then(function(){return self.skipWaiting();}));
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
  var path=new URL(r.url).pathname;
  if(path.indexOf('/templates/')!==-1){ e.respondWith(templateFetch(r)); return; }
  /* an older address with a version in its name (a Home screen icon made from it) opens the newest app */
  if(r.mode==='navigate'&&/\/Cable_Scan_Log_Mobile_v[\d.]+\.html$/.test(path)){
    e.respondWith(caches.match(PAGE).then(function(hit){ return hit||fetch(r); }));
    return;
  }
  e.respondWith(caches.match(r,{ignoreSearch:true}).then(function(hit){
    if(hit) return hit;
    return fetch(r).catch(function(){
      return r.mode==='navigate'?caches.match(PAGE):Response.error();
    });
  }));
});
