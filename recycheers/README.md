# Halaman depan recycheers.saycheers.com

Penjelasan program lebih dulu, lalu form login. Aplikasi RecyCheers berjalan di Laravel, terpisah dari
situs Astro di repo ini, jadi folder ini **tidak ikut ter-build atau ter-deploy** bersama saycheers.com.

## Cara pasang
1. Backup view login yang sekarang tampil di `/`.
2. Salin `public/landing/` ke folder aset aplikasi, sehingga `https://recycheers.saycheers.com/public/landing/landing.css` bisa dibuka.
3. Salin `resources/views/landing.blade.php` ke `resources/views/`.
4. Pindahkan blok pesan (alert) dari view login lama ke tempat yang ditandai di dalam `#masuk`.
   Tanpa ini, pesan "password salah" bisa tidak muncul: nama session yang dipakai aplikasi tidak terlihat dari luar.
5. Di controller untuk `/`, ganti nama view menjadi `landing`. Logika untuk pengguna yang sudah login tidak berubah.
6. Jalankan `php artisan view:clear`.

Route yang dipakai tidak berubah: `POST /do_signin` (`userid`, `password`, `_token`), `/signup`, `/forget`.

## Uji setelah dipasang
- Login benar, login salah (pesan terlihat tanpa menggulir), lupa password, daftar.
- Setelah logout, pengunjung kembali ke halaman ini.
- Pindai QR stiker dengan ponsel.

## Sumber isi
| Pernyataan | Sumber | Status |
| --- | --- | --- |
| Program CSR, sampah dihitung dan ditukar hadiah, WhatsApp 0818 0287 2020 | Stiker tong sampah | Dari Cheers |
| Area: Kota Surabaya, Kab. Sidoarjo, Kota dan Kab. Malang | Pilihan kota di form daftar, dicek 28 Des 2026 | Sesuai sistem |
| Jemput gratis, 1 karton = 1 stamp, tukar produk CHEERS, sejak akhir 2020 | Artikel kolaborasi SPIL, Nov 2022 | Perlu konfirmasi masih berlaku |
| Mitra daur ulang, tatakan gelas | Artikel yang sama | Perlu konfirmasi masih berlaku |
| Hanya kemasan CHEERS | Halaman Keberlanjutan; artikel SPIL menyebut semua AMDK | Perlu keputusan |

Belum ada datanya, jadi halaman mengarahkan ke WhatsApp: jumlah stamp per hadiah, dan pencatatan sampah yang dimasukkan ke tong.
