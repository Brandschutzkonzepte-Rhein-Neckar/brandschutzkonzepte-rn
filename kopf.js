/* Kopfzeile der Unterseiten: schrumpfen beim Scrollen, Handy-Menü */
(()=>{const $=i=>document.getElementById(i),hd=$('hd'),mn=$('mnav'),mb=$('mbtn');if(!hd||!mn)return;
const s=()=>hd.classList.toggle('sc',scrollY>20);addEventListener('scroll',s,{passive:true});s();
const open=o=>{mn.classList.toggle('op',o);mb.setAttribute('aria-expanded',o);document.body.style.overflow=o?'hidden':'';if(o)setTimeout(()=>$('mclose').focus(),50);else mb.focus()};
mb.onclick=()=>open(true);$('mclose').onclick=()=>open(false);
mn.querySelectorAll('a').forEach(a=>a.addEventListener('click',()=>{mn.classList.remove('op');mb.setAttribute('aria-expanded',false);document.body.style.overflow=''}));
addEventListener('keydown',e=>{if(!mn.classList.contains('op'))return;if(e.key==='Escape')return open(false);if(e.key!=='Tab')return;const f=[...mn.querySelectorAll('a,button')],a=f[0],z=f[f.length-1];if(e.shiftKey&&document.activeElement===a){e.preventDefault();z.focus()}else if(!e.shiftKey&&document.activeElement===z){e.preventDefault();a.focus()}});
})();
