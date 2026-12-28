{{--
  Halaman depan recycheers.saycheers.com: penjelasan program, lalu form login.
  Menggantikan view login yang sekarang tampil di "/". Cara pasang: recycheers/README.md
--}}
<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>RecyCheers: tukar sampah plastik, dapat hadiah</title>
  <meta name="description" content="Kumpulkan kemasan plastik bekas CHEERS, kami jemput gratis di Surabaya, Sidoarjo, dan Malang. Setiap karton bernilai satu stamp untuk ditukar dengan produk CHEERS.">
  <link rel="canonical" href="{{ url('/') }}">
  <meta property="og:type" content="website">
  <meta property="og:locale" content="id_ID">
  <meta property="og:title" content="RecyCheers: tukar sampah plastik, dapat hadiah">
  <meta property="og:description" content="Sampah plastik dijemput gratis, dikumpulkan jadi stamp, ditukar dengan produk CHEERS.">
  <meta property="og:url" content="{{ url('/') }}">
  <meta property="og:image" content="{{ url('public/landing/og-recycheers.jpg') }}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="theme-color" content="#173f12">
  <link rel="icon" type="image/x-icon" href="{{ url('public/img/favico.ico') }}">
  <link rel="preload" as="image" href="{{ url('public/landing/logo-recycheers.webp') }}">
  <link rel="stylesheet" href="{{ url('public/landing/landing.css') }}">
</head>
<body>
<a class="skip" href="#isi">Langsung ke isi</a>

<header class="top">
  <nav class="wrap" aria-label="Navigasi utama">
    <a class="home" href="{{ url('/') }}">RecyCheers</a>
    <a class="opt" href="#cara">Cara kerja</a>
    <a class="opt" href="#area">Area jemput</a>
    <a class="opt" href="#tanya">Tanya jawab</a>
    <a class="masuk" href="#masuk">Masuk</a>
  </nav>
</header>

<main id="isi">
  <section class="hero">
    <div class="wrap">
      <img class="logo" src="{{ url('public/landing/logo-recycheers.webp') }}" width="1224" height="611" alt="Logo RecyCheers" fetchpriority="high">
      <div class="kata">
        <h1>Tukar sampah, dapat hadiah</h1>
        <p>Kumpulkan kemasan plastik bekas CHEERS. Kami jemput gratis ke alamat Anda, dan setiap karton yang terkumpul bisa ditukar dengan produk CHEERS.</p>
        <p class="aksi">
          <a class="btn merah" href="{{ url('/signup') }}">Daftar sekarang</a>
          <a class="btn garis" href="#cara">Lihat cara kerjanya</a>
        </p>
        <p class="kecil">Sudah punya akun? <a href="#masuk">Masuk di sini</a></p>
      </div>
    </div>
  </section>

  <section class="apa">
    <div class="wrap dua">
      <h2>Apa itu RecyCheers?</h2>
      <div>
        <p class="besar">RecyCheers adalah program tanggung jawab sosial PT Atlantic Biruraya, produsen air minum CHEERS, agar masyarakat lebih mudah menyalurkan sampah plastik untuk didaur ulang.</p>
        <p>Program ini berjalan sejak akhir 2020 dan tidak memungut biaya dari peserta. Setiap sampah yang Anda tukar dihitung, lalu ditukar dengan hadiah.</p>
      </div>
    </div>
  </section>

  <section class="cara" id="cara">
    <div class="wrap">
      <h2>Dari botol kosong jadi hadiah</h2>
      <ol>
        <li>
          <svg viewBox="34 0 120 100" aria-hidden="true"><rect x="36" y="6" width="48" height="88" rx="9" fill="#173f12"/><rect x="41" y="14" width="38" height="68" rx="3" fill="#fff"/><circle cx="60" cy="33" r="8" fill="#3f9a2b"/><path d="M46 54c0-9 6-13 14-13s14 4 14 13z" fill="#3f9a2b"/><rect x="46" y="62" width="28" height="11" rx="5.5" fill="#d3202a"/><circle cx="60" cy="88" r="2.6" fill="#fff"/></svg>
          <h3>Buat akun</h3>
          <p>Daftar di website ini dengan alamat tempat sampah akan dijemput.</p>
        </li>
        <li>
          <svg viewBox="14 0 120 100" aria-hidden="true"><g id="botol"><rect x="41" y="8" width="10" height="7" rx="1.5" fill="#d3202a"/><path d="M42 16h8v5c0 4 6 6 6 13v30H36V34c0-7 6-9 6-13z" fill="#5cc8e6"/><path d="M36 40h20v11H36z" fill="#fff"/></g><use href="#botol" x="23" y="-3"/><path d="M22 50h76v44H22z" fill="#c98d4e"/><path d="M78 50h20v44H78z" fill="#ac7239"/><path d="M22 50h76l8-9H92l-6 5H34l-6-5H14z" fill="#dfa868"/><path d="M42 72h18M42 79h12" stroke="#7d4f22" stroke-width="3" stroke-linecap="round"/></svg>
          <h3>Kumpulkan satu karton</h3>
          <p>Masukkan kemasan plastik bekas CHEERS ke dalam karton sampai penuh.</p>
        </li>
        <li>
          <svg viewBox="6 0 120 100" aria-hidden="true"><path d="M6 24h68v50H6z" fill="#3f9a2b"/><path d="M6 60h68v14H6z" fill="#2d7a1d"/><path d="M74 38h20l18 19v17H74z" fill="#d3202a"/><path d="M81 44h11l11 13H81z" fill="#d9f2fa"/><path d="M40 31c12 0 15 8 14 18-11 1-18-4-14-18zm-3 9c-8-1-12 3-11 11 7 1 12-2 11-11z" fill="#fff"/><g fill="#173f12"><circle cx="28" cy="76" r="11"/><circle cx="90" cy="76" r="11"/></g><g fill="#fff"><circle cx="28" cy="76" r="4.5"/><circle cx="90" cy="76" r="4.5"/></g></svg>
          <h3>Ajukan penjemputan</h3>
          <p>Masuk ke akun, kirim permintaan jemput, dan tim CHEERS datang tanpa biaya.</p>
        </li>
        <li>
          <svg viewBox="12 0 120 100" aria-hidden="true"><path d="M12 22h96v60H12z" fill="#fff"/><path d="M12 22h96v13H12z" fill="#3f9a2b"/><path d="M12 82h96v4H12z" fill="#b9d5b0"/><g fill="none" stroke="#b9d5b0" stroke-width="2.5" stroke-dasharray="4 4"><circle cx="87" cy="58" r="14"/></g><g transform="rotate(-10 46 58)"><circle cx="46" cy="58" r="19" fill="#d3202a"/><circle cx="46" cy="58" r="15" fill="none" stroke="#fff" stroke-width="2"/><path d="M38 58l6 6 11-12" fill="none" stroke="#fff" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/></g></svg>
          <h3>Tukar stamp</h3>
          <p>Kumpulkan stamp, lalu tukar dengan produk CHEERS setelah jumlahnya cukup.</p>
        </li>
      </ol>
      <p class="rumus"><strong>1 karton = 1 stamp</strong><span>Tidak ada biaya penjemputan.</span></p>
    </div>
  </section>

  <section class="area" id="area">
    <div class="wrap dua">
      <div>
        <h2>Area penjemputan</h2>
        <p>Pendaftaran saat ini dibuka untuk alamat di empat wilayah Jawa Timur ini.</p>
        <p>Alamat Anda di luar daftar? <a href="https://wa.me/6281802872020">Tanyakan lewat WhatsApp</a> sebelum mendaftar.</p>
      </div>
      <ul>
        <li>Kota Surabaya</li>
        <li>Kab. Sidoarjo</li>
        <li>Kota Malang</li>
        <li>Kab. Malang</li>
      </ul>
    </div>
  </section>

  <section class="akun" id="masuk">
    <svg class="ombak" viewBox="0 0 1440 90" preserveAspectRatio="none" aria-hidden="true"><path d="M0 90V52C240 4 470 0 720 34s480 44 720 2v54z" fill="#fff"/><path d="M0 90V62C240 14 470 10 720 44s480 44 720 2v44z" fill="#08705f"/></svg>
    <div class="wrap dua">
      <div class="kartu">
        <h2>Masuk ke akun Anda</h2>
        {{-- PINDAHKAN KE SINI blok pesan (alert) dari view login lama, apa adanya. --}}
        @if ($errors->any())
          <div class="alert alert-danger" role="alert">{{ $errors->first() }}</div>
        @endif
        <form method="POST" action="{{ url('/do_signin') }}">
          @csrf
          <label for="userid">User ID</label>
          <input id="userid" type="text" name="userid" value="{{ old('userid') }}" autocomplete="username" autocapitalize="none" spellcheck="false" required>
          <label for="password">Password</label>
          <input id="password" type="password" name="password" autocomplete="current-password" required>
          <button class="btn merah" type="submit">Masuk</button>
        </form>
        <p><a href="{{ url('/forget') }}">Lupa password?</a></p>
      </div>
      <div class="baru">
        <h2>Belum punya akun?</h2>
        <p>Siapkan data berikut sebelum mengisi formulir pendaftaran:</p>
        <ul>
          <li>Nama lengkap, tempat dan tanggal lahir</li>
          <li>Nomor handphone dan email aktif</li>
          <li>Alamat lengkap sampai desa atau kelurahan</li>
          <li>User ID pilihan Anda, 6 sampai 15 karakter</li>
        </ul>
        <a class="btn putih" href="{{ url('/signup') }}">Buat akun</a>
      </div>
    </div>
  </section>

  <section class="tanya" id="tanya">
    <div class="wrap dua">
      <h2>Yang sering ditanyakan</h2>
      <div>
        <details open>
          <summary>Saya memindai QR di tong sampah RecyCheers. Lalu apa?</summary>
          <p>Anda sudah di tempat yang tepat. Buat akun dulu, lalu ajukan penjemputan saat karton Anda penuh. Untuk sampah yang sudah Anda masukkan ke tong, tanyakan pencatatannya ke WhatsApp Center.</p>
        </details>
        <details>
          <summary>Sampah apa yang bisa ditukar?</summary>
          <p>Kemasan plastik bekas air minum CHEERS. Punya kemasan merek lain? Tanyakan dulu lewat WhatsApp Center sebelum mengumpulkan.</p>
        </details>
        <details>
          <summary>Apakah penjemputan dikenai biaya?</summary>
          <p>Tidak. Sampah dijemput gratis di alamat yang Anda tulis, selama masih di area penjemputan.</p>
        </details>
        <details>
          <summary>Hadiahnya apa?</summary>
          <p>Produk CHEERS. Jumlah stamp yang dibutuhkan bisa Anda tanyakan ke WhatsApp Center.</p>
        </details>
        <details>
          <summary>Sampahnya dibawa ke mana?</summary>
          <p>Didaur ulang bersama mitra kami menjadi barang yang punya nilai ekonomi. Salah satu hasilnya adalah tatakan gelas.</p>
        </details>
      </div>
    </div>
  </section>
</main>

<footer>
  <div class="wrap dua">
    <div>
      <p>WhatsApp Center</p>
      <a class="wa" href="https://wa.me/6281802872020">0818 0287 2020</a>
    </div>
    <div>
      <p class="sosial">
        <a href="https://www.saycheers.com">saycheers.com</a>
        <a href="https://www.instagram.com/cheerswater">Instagram</a>
        <a href="https://www.facebook.com/CheersWater/">Facebook</a>
        <a href="https://www.youtube.com/c/Saycheers">YouTube</a>
      </p>
      <p>RecyCheers adalah program CSR PT Atlantic Biruraya, produsen CHEERS Better Drinking Water.</p>
    </div>
  </div>
</footer>

<script>
  // Login gagal memuat ulang halaman ini dari atas: bawa pengunjung ke pesannya.
  (function () {
    var pesan = document.querySelector('#masuk .alert');
    if (pesan) pesan.scrollIntoView({ block: 'center' });
  })();
</script>
</body>
</html>
