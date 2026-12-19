(function(){
  var m=document.querySelector('.menu'),n=document.getElementById('nav');
  if(m&&n)m.addEventListener('click',function(){var o=n.classList.toggle('open');m.setAttribute('aria-expanded',o)});
  var fs=document.querySelectorAll('.f');
  function apply(f){fs.forEach(function(b){b.classList.toggle('on',b.dataset.f===f)});
    document.querySelectorAll('.grp').forEach(function(g){g.classList.toggle('hide',f!=='all'&&g.dataset.g!==f)});}
  fs.forEach(function(b){b.addEventListener('click',function(){apply(b.dataset.f);try{history.replaceState(null,'',b.dataset.f==='all'?location.pathname:'#'+b.dataset.f)}catch(e){}})});
  if(fs.length&&location.hash){var h=location.hash.slice(1);if(['safety','engg','mgmt','intl'].indexOf(h)>-1)apply(h);}
})();
(function(){
  var fs=document.getElementById('fs'),fc=document.getElementById('fc'),go=document.getElementById('fgo');
  if(!fs||!fc||!go)return;
  var all=[].slice.call(fc.options).map(function(o){return o.cloneNode(true)});
  fs.addEventListener('change',function(){fc.innerHTML='';all.forEach(function(o){if(!fs.value||o.dataset.s===fs.value)fc.appendChild(o.cloneNode(true))})});
  go.addEventListener('click',function(){if(fc.value)location.href=fc.value});
})();
(function(){
  // blog category filter (cards carry data-s)
  var g=document.querySelector('.bloggrid'); if(g){
    document.querySelectorAll('.f').forEach(function(b){b.addEventListener('click',function(){
      var f=b.dataset.f; document.querySelectorAll('.f').forEach(function(x){x.classList.toggle('on',x===b)});
      g.querySelectorAll('.card').forEach(function(c){c.style.display=(f==='all'||c.dataset.s===f)?'':'none'});
    })});
  }
  document.querySelectorAll('.copylink').forEach(function(b){b.addEventListener('click',function(){
    try{navigator.clipboard.writeText(b.dataset.url).then(function(){b.textContent=b.dataset.done})}catch(e){}
  })});
})();
