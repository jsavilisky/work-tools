/* Bid Tools only: a small message board between the Test Times tab and the Job Bid tab.
   Test Times calls TTBUS.emit('memory', {fh, name, saved, pdfs, fixes}) when it picks, saves or drops its memory file.
   Job Bid asks TTBUS.last('memory') when it opens and listens with TTBUS.on('memory', 'bid', fn).
   Only the file's handle and a few numbers pass through; nothing is written, sent or kept anywhere. */
window.TTBUS=(function(){
  var last={},subs={};
  return{
    emit:function(name,data){last[name]=data;var s=subs[name]||{};Object.keys(s).forEach(function(k){try{s[k](data)}catch(e){}})},
    on:function(name,key,fn){(subs[name]=subs[name]||{})[key]=fn},
    last:function(name){return last[name]||null}
  };
})();
