# RecyCheers: landing page statis

Halaman jembatan yang menjelaskan program sebelum pengunjung masuk ke aplikasi di recycheers.saycheers.com.
HTML dan CSS, tanpa form; JavaScript hanya untuk membuka menu di ponsel. **Program/backend yang berjalan tidak diubah.**
Folder ini tidak ikut ter-build bersama situs Astro di repo ini.

Copy ditinjau lewat komentar di artifact; `index.html` di sini adalah sumbernya.

## Tautan ke aplikasi
- Masuk: `https://recycheers.saycheers.com/?masuk=1` (aplikasi mengabaikan parameternya dan tetap menampilkan login)
- Daftar: `/signup`, lupa password: `/forget`

## Cara tayang (usulan, belum diuji di server)
QR di tong sampah mengarah ke `/`, yang sekarang berisi login. Supaya pemindai QR melihat halaman ini dulu:
1. Unggah isi folder ini ke `public/bridge/`.
2. Alihkan `/` ke halaman ini, kecuali bila ada `masuk=1`. Contoh Apache, di atas aturan Laravel:
   ```apache
   RewriteCond %{REQUEST_METHOD} GET
   RewriteCond %{QUERY_STRING} !(^|&)masuk=1
   RewriteRule ^$ /public/bridge/index.html [R=302,L]
   ```
3. Uji login salah: pesan error harus tetap terlihat. Bila aplikasi mengembalikan ke `/` tanpa parameter,
   pengunjung akan mendarat di halaman ini dan pesannya hilang. Uji juga logout dan pengguna yang sudah login.

## Sumber isi
| Pernyataan | Sumber | Status |
| --- | --- | --- |
| Hanya kemasan CHEERS, WhatsApp 0877 7724 3377 | Keputusan Cheers, 28 Des 2026 | Berlaku sampai ada perubahan |
| Program CSR, sampah dihitung dan ditukar hadiah | Stiker tong sampah | Dari Cheers |
| Area: Kota Surabaya, Kab. Sidoarjo, Kota dan Kab. Malang | Pilihan kota di form daftar, dicek 28 Des 2026 | Sesuai sistem |
| Jemput gratis, 1 karton = 1 stamp, tukar produk CHEERS, sejak akhir 2020, tatakan gelas | Artikel kolaborasi SPIL, Nov 2022 | Perlu konfirmasi masih berlaku |

Belum ada datanya: jumlah stamp per hadiah.
Sampah di tong tidak dihitung sebagai stamp; tong hanya untuk membangun kesadaran.
Stiker tong mencantumkan WhatsApp lain, 0818 0287 2020. Nomor itu tetap aktif dan dibiarkan.
