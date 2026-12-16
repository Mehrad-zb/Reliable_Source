(function(){
  var d=document;
  // blog index: category filter + search
  var grid=d.getElementById('posts');
  if(grid){
    var cards=[].slice.call(grid.querySelectorAll('.post-card')), cat='all', q='';
    function apply(){var shown=0;cards.forEach(function(c){var ok=(cat==='all'||c.dataset.cat===cat)&&(!q||c.textContent.toLowerCase().indexOf(q)>-1);c.hidden=!ok;if(ok)shown++;});d.getElementById('no-posts').hidden=shown>0;}
    d.querySelectorAll('.filters button').forEach(function(b){b.addEventListener('click',function(){d.querySelectorAll('.filters button').forEach(function(x){x.classList.remove('on');});b.classList.add('on');cat=b.dataset.cat;apply();});});
    var s=d.getElementById('post-search'); if(s)s.addEventListener('input',function(){q=s.value.trim().toLowerCase();apply();});
  }
  // post page: comments
  var box=d.getElementById('comments'); if(!box)return;
  var slug=box.dataset.post, list=d.getElementById('c-list'), count=d.getElementById('c-count'), form=d.getElementById('c-form'), msg=form.querySelector('.msg'), born=Date.now();
  function fmt(t){try{return new Date(t*1000).toLocaleDateString('en-CA',{year:'numeric',month:'long',day:'numeric'});}catch(e){return '';}}
  function render(items){
    list.innerHTML='';
    count.textContent=items.length?items.length+(items.length===1?' comment':' comments'):'Comments';
    if(!items.length){var p=d.createElement('p');p.className='c-empty';p.textContent='No comments yet. Be the first to ask a question or share your experience.';list.appendChild(p);return;}
    items.forEach(function(c){
      var a=d.createElement('div');a.className='comment';
      var b=d.createElement('b');b.textContent=c.name; var t=d.createElement('time');t.textContent=fmt(c.time); var p=d.createElement('p');p.textContent=c.text;
      a.appendChild(b);a.appendChild(t);a.appendChild(p);list.appendChild(a);
    });
  }
  function load(){fetch('/api/comments.php?post='+encodeURIComponent(slug)).then(function(r){return r.json();}).then(function(j){render(j.comments||[]);}).catch(function(){render([]);});}
  form.addEventListener('submit',function(e){
    e.preventDefault();
    var data={post:slug,t:Date.now()-born}; new FormData(form).forEach(function(v,k){data[k]=v;});
    var btn=form.querySelector('button');btn.disabled=true;msg.className='msg';
    fetch('/api/comments.php',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)})
      .then(function(r){return r.json();})
      .then(function(j){if(j.ok){msg.className='msg ok';msg.textContent='Thanks, your comment is posted.';form.reset();born=Date.now();load();}else{msg.className='msg err';msg.textContent=j.error||'Could not post your comment.';}})
      .catch(function(){msg.className='msg err';msg.textContent='Could not post right now. Please try again.';})
      .then(function(){btn.disabled=false;});
  });
  load();
})();
