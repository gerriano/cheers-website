# RecyCheers: landing page statis

Halaman jembatan yang menjelaskan program sebelum pengunjung masuk ke aplikasi di recycheers.saycheers.com.
HTML dan CSS, tanpa form; JavaScript hanya untuk membuka menu di ponsel. **Program/backend yang berjalan tidak diubah.**
Folder ini tidak ikut ter-build bersama situs Astro di repo ini.

Copy ditinjau lewat komentar di artifact; `index.html` di sini adalah sumbernya.

## Staging
Branch `staging/recycheers` tayang di proyek Vercel `recycheers-staging`, terpisah dari `cheers-website` (staging saycheers.com).
`vercel.json` di folder ini hanya menyalin file halaman, jadi README ini tidak ikut tayang, dan mesin pencari diminta tidak mengindeks.
Di branch ini `vercel.json` di root mematikan deployment `cheers-website`. Jangan merge perubahan itu ke branch situs utama.

## Tautan
- Semua tombol utama: WhatsApp 0877 7724 3377 dengan pesan awal. Penjemputan diproses manual sampai backend siap.
- Akun lama: `https://recycheers.saycheers.com/?masuk=1` (aplikasi mengabaikan parameternya dan tetap menampilkan login)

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
| Hanya botol dan cup CHEERS, WhatsApp 0877 7724 3377, istilah tunggal "stamp" (1 karton ukuran apa pun = 1 stamp) untuk ditukar hadiah dan merchandise | Keputusan Cheers, 28 Des 2026 | Berlaku sampai ada perubahan |
| Jemput manual lewat WhatsApp, gratis tanpa minimum, 1 karton = 1 stamp, sejak akhir 2020, tatakan gelas | Konfirmasi tim brandcom, 28 Des 2026 | Menunggu konfirmasi stakeholders sebelum tayang |
| Area: Kota Surabaya dan Kab. Sidoarjo | Konfirmasi tim brandcom, 28 Des 2026 | Malang belum pernah dijemput; form daftar aplikasi masih menawarkannya |

Belum ada datanya: daftar hadiah dan merchandise beserta jumlah stampnya.
Sampah di tong tidak dihitung sebagai stamp; tong hanya untuk membangun kesadaran.
Stiker tong mencantumkan WhatsApp lain, 0818 0287 2020. Nomor itu tetap aktif dan dibiarkan.
