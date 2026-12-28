const b=document.getElementById('menu'),n=document.querySelector('nav');
if(b)b.onclick=()=>{
 const open=n.classList.toggle('open');
 b.setAttribute('aria-expanded',open);
 b.setAttribute('aria-label',open?'Close menu':'Open menu');
};
document.querySelectorAll('[data-confirm]').forEach(f=>f.onsubmit=()=>confirm('Delete this item?'));

const galleryDialog=document.getElementById('gallery-dialog');
if(galleryDialog){
 const dialogImage=galleryDialog.querySelector('img');
 document.querySelectorAll('[data-gallery-image]').forEach(photo=>photo.onclick=()=>{
  dialogImage.src=photo.dataset.galleryImage;
  dialogImage.alt=photo.dataset.galleryTitle;
  galleryDialog.querySelector('h2').textContent=photo.dataset.galleryTitle;
  galleryDialog.querySelector('p').textContent=photo.dataset.galleryBody;
  galleryDialog.showModal();
 });
 galleryDialog.querySelector('.gallery-close').onclick=()=>galleryDialog.close();
 galleryDialog.onclick=e=>{if(e.target===galleryDialog)galleryDialog.close()};
}
