// app.js
// Ön tanımlı soru-cevap sözlüğü, tanışma/selamlaşma ifadeleri de dahil.

// Soru-Cevap veri tabanı
const qa = {
  // Tanışma / Selamlaşma
  "merhaba": "Merhaba! Nasılsın?",
  "selam": "Selam! Sana nasıl yardımcı olabilirim?",
  "nasılsın": "Ben bir yapay zekâyım, hep hazırım 😊 Sen nasılsın?",
  "iyi misin": "Evet, teşekkürler! Seninle konuşmak güzeldi.",
  "günaydın": "Günaydın! İyi bir gün olsun senin için.",
  "iyi akşamlar": "İyi akşamlar! Gecen huzurlu geçsin.",
  "teşekkür ederim": "Rica ederim! Başka bir şey istersen sorabilirsin.",

  // Coğrafya
  "türkiye'nin başkenti nedir": "Ankara.",
  "fransa'nın başkenti nedir": "Paris.",
  "almanya'nın başkenti nedir": "Berlin.",
  "ingiltere'nin başkenti nedir": "Londra.",
  "italya'nın başkenti nedir": "Roma.",
  "dünyanın en büyük okyanusu hangisidir": "Pasifik Okyanusu.",
  "dünyanın en yüksek dağı hangisidir": "Everest (≈8,848 m).",
  "dünyanın en derin noktası neresidir": "Mariana Çukuru (Challenger Deep).",
  "en büyük kıta hangisidir": "Asya.",
  "en küçük ülke hangisidir": "Vatikan Şehri.",

  // Bilim
  "dünyanın uydusu nedir": "Ay.",
  "güneş sistemi kaç gezegenden oluşur": "8 gezegen (Merkür’den Neptün’e).",
  "ışık hızı kaç km/s": "Yaklaşık 299,792 km/s.",
  "su kaç derecede donar": "0 °C (normal atmosfer basıncında).",
  "su kaç derecede kaynar": "100 °C (deniz seviyesinde).",
  "insanın ortalama vücut sıcaklığı kaçtır": "Yaklaşık 36.5–37.0 °C.",
  "atom nedir": "Maddenin temel yapı taşı; çekirdeği ve elektronları vardır.",
  "dna nedir": "Deoksiribonükleik asit — genetik bilgiyi taşır.",
  "hcl bir asit midir": "Evet — hidroklorik asit (güçlü asit).",
  "ph değeri neyi gösterir": "Çözeltinin asidik veya bazik olduğunu (0-14 arası) gösterir.",

  // Tarih
  "abd'nin başkenti neresidir": "Washington, D.C.",
  "osmanlı imparatorluğu ne zaman yıkıldı": "Resmî olarak 1922/23’te.",
  "ikinci dünya savaşı ne zaman bitti": "1945’te sona erdi.",
  "ilk insan aya ne zaman indi": "1969 — Neil Armstrong, Apollo 11 (20 Temmuz 1969).",
  "sanayi devrimi ne zaman başladı": "18. yüzyıl sonları / 19. yüzyıl başları.",

  // Teknoloji
  "html nedir": "HyperText Markup Language — web sayfalarının iskeletidir.",
  "css nedir": "Cascading Style Sheets — web sayfalarının stilini belirler.",
  "javascript nedir": "Web sayfalarında etkileşim sağlayan programlama dilidir.",
  "cpu nedir": "Central Processing Unit — bilgisayarın işlemcisidir.",
  "ram nedir": "Random Access Memory — geçici çalışma belleğidir.",
  "ssd nedir": "Solid State Drive — mekanik olmayan hızlı depolama birimidir.",

  // Matematik & sayılar
  "pi sayısı kaçtır": "Yaklaşık 3.141592653589793.",
  "bir düzine kaçtır": "12.",
  "fibonacci dizisinin ilk terimleri": "0, 1, 1, 2, 3, 5, 8, …",
  "bir saat kaç dakikadır": "60 dakika.",
  "bir gün kaç saattir": "24 saat.",

  // Diğer genel bilgi
  "dünyanın yüzeyinin yüzde kaçı su ile kaplıdır": "Yaklaşık %71.",
  "evrenin yaşı yaklaşık kaçtır": "Yaklaşık 13.8 milyar yıl.",
  "bir yıl kaç gündür": "Yaklaşık 365 gün (artık yılda 366).",
  "birleşmiş milletler ne zaman kuruldu": "1945’te."
};

// Normalize fonksiyonu
function normalize(s) {
  return s.trim().toLowerCase().replace(/[.,?!;:]/g,'').replace(/ı/g,'i').replace(/İ/g,'i');
}

// Matematiksel ifade kontrol ve güvenli değerlendirme
function isMathExpression(s) {
  return /^[0-9+\-*/().\s]+$/.test(s.trim());
}
function safeEval(expr) {
  if(!isMathExpression(expr)) throw new Error('İfade yalnızca rakam, boşluk ve +-*/() . karakterlerini içermelidir.');
  let bal=0;
  for(let ch of expr) {
    if(ch==='(') bal++;
    if(ch===')') bal--;
    if(bal<0) throw new Error('Parantez hatası');
  }
  if(bal!==0) throw new Error('Parantez hatası');
  if(/[+\-*/]{2,}/.test(expr.replace(/\s+/g,''))) throw new Error('Geçersiz aritmetik ifade');
  try {
    const fn = new Function('return ('+expr+')');
    const res = fn();
    if(typeof res === 'number' && isFinite(res)) return res;
    throw new Error('Sonuç geçerli bir sayı değil');
  } catch(e) {
    throw new Error('Hesaplama başarısız: '+e.message);
  }
}

// UI işlemleri
const input = document.getElementById('inputQuery');
const askBtn = document.getElementById('askBtn');
const output = document.getElementById('output');
const qaListEl = document.getElementById('qaList');
const historyEl = document.createElement('div');
historyEl.className = 'history';
document.querySelector('.card').appendChild(historyEl);

function renderQaList() {
  qaListEl.innerHTML = '';
  const keys = Object.keys(qa).sort().slice(0,80);
  keys.forEach(k => {
    const d = document.createElement('div');
    d.className = 'qa-item';
    d.innerHTML = `<strong>${k}</strong>`;
    d.addEventListener('click', () => { input.value = k; ask(); });
    qaListEl.appendChild(d);
  });
}

function pushHistory(q, a) {
  const el = document.createElement('div');
  el.className = 'qa-item';
  el.innerHTML = `<strong>${q}</strong><div class="small">${a}</div>`;
  historyEl.prepend(el);
}

function ask() {
  const raw = input.value || '';
  if(!raw.trim()) {
    output.textContent = 'Lütfen bir soru veya ifade girin.';
    return;
  }
  if(isMathExpression(raw)) {
    try {
      const res = safeEval(raw);
      output.textContent = raw + ' = ' + res;
      pushHistory(raw, res);
      return;
    } catch(e) {
      output.textContent = 'Hesaplama hatası: ' + e.message;
      return;
    }
  }
  const key = normalize(raw);
  if(qa[key]) {
    output.textContent = qa[key];
    pushHistory(raw, qa[key]);
    return;
  }
  let best = null, bestScore = 0;
  Object.keys(qa).forEach(k => {
    const nk = normalize(k);
    if(nk.includes(key) || key.includes(nk)) {
      const score = Math.max(nk.length, key.length);
      if(score > bestScore) { bestScore = score; best = qa[k]; }
    }
  });
  if(best) {
    output.textContent = best;
    pushHistory(raw, best);
    return;
  }
  const suggestions = Object.keys(qa).slice(0,6).map(s => `<strong>${s}</strong>`).join('<br/>');
  output.innerHTML = `Bilmiyorum — ama benzer sorular:<br/>${suggestions}`;
  pushHistory(raw, 'Bilinmiyor (öneriler verildi)');
}

askBtn.addEventListener('click', ask);
input.addEventListener('keydown', e => { if(e.key === 'Enter') ask(); });

// İlk listeyi render et
renderQaList();
