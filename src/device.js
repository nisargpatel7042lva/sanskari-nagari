// What the game is running on. Phones and tablets get touch controls and a lighter city. Add ?touch=1 to the address to try that on a computer.
const ua = navigator.userAgent, ask = new URLSearchParams(location.search).get('touch');
export const touch = ask ? ask !== '0' : /Android|iPhone|iPad|iPod|Mobile/i.test(ua) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1) || (matchMedia('(pointer: coarse)').matches && !matchMedia('(any-pointer: fine)').matches);
export const lite = touch;
document.documentElement.classList.toggle('touch', touch);
