// A palheta pulsa enquanto a assinatura sonora toca
(() => {
  let audio;
  document.querySelectorAll('.som').forEach(b => {
    b.innerHTML = `<img src="marca/simbolo-${b.closest('.cl') ? 'vermelho' : 'claro'}.svg" alt="">`;
    b.addEventListener('click', () => {
      audio ||= new Audio('som/assinatura.mp3');
      audio.currentTime = 0; audio.play().catch(() => {});
      b.classList.remove('on'); b.getBoundingClientRect(); b.classList.add('on');
    });
  });
})();
