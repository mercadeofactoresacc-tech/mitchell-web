const hdr=document.querySelector('header.top');
const onScroll=()=>hdr.classList.toggle('solid',scrollY>40||hdr.dataset.solid==='1');
addEventListener('scroll',onScroll,{passive:true});onScroll();
const b=document.querySelector('.burger'),m=document.querySelector('.menu');
if(b)b.addEventListener('click',()=>{m.classList.toggle('open');b.textContent=m.classList.contains('open')?'✕':'☰'});
document.querySelectorAll('.thumbs button').forEach(t=>t.addEventListener('click',()=>{
  document.querySelector('.viewer .big img').src=t.dataset.big;
  document.querySelectorAll('.thumbs button').forEach(x=>x.classList.remove('on'));t.classList.add('on');
}));
