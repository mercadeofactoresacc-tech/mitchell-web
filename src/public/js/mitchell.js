const hdr=document.querySelector('header.top');
const onScroll=()=>hdr.classList.toggle('solid',scrollY>40||hdr.dataset.solid==='1');
addEventListener('scroll',onScroll,{passive:true});onScroll();
const b=document.querySelector('.burger'),m=document.querySelector('.menu');
if(b)b.addEventListener('click',()=>{m.classList.toggle('open');b.textContent=m.classList.contains('open')?'✕':'☰'});
document.querySelectorAll('.thumbs button').forEach(t=>t.addEventListener('click',()=>{
  document.querySelector('.viewer .big img').src=t.dataset.big;
  document.querySelectorAll('.thumbs button').forEach(x=>x.classList.remove('on'));t.classList.add('on');
}));

const mb=document.querySelector('.fab-m-link'),mg=document.getElementById('mascota-globo');
if(mb&&mg){
  const abrir=v=>{mg.hidden=!v;mb.setAttribute('aria-expanded',v)};
  mb.addEventListener('click',()=>abrir(mg.hidden));
  mg.querySelector('.mg-x').addEventListener('click',()=>abrir(false));
  document.addEventListener('keydown',e=>{if(e.key==='Escape')abrir(false)});
  setTimeout(()=>{if(!sessionStorage.getItem('mg')){abrir(true);sessionStorage.setItem('mg','1');setTimeout(()=>abrir(false),7000)}},4000);
}
