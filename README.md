# Netflix Relay — Railway

1. Buat bot khusus satu pemilik melalui /newbot di @BotFather. Aktifkan Bot-to-Bot Communication Mode. Bot tujuan @skystoreautobot juga harus mengaktifkan mode itu dan menerima perintah dari bot.
2. Ekstrak ZIP. Unggah isinya ke root repositori GitHub privat. Jangan unggah token atau file .env.
3. Railway → New Project → Deploy from GitHub repo. Pilih repo tersebut.
4. Buka service → Variables. Isi BOT_TOKEN dengan token dari BotFather, OWNER_ID dengan ID numerik Telegram Anda (bukan username atau ID bot). Terapkan perubahan dan deploy ulang jika build pertama sudah berjalan tanpa variabel.
5. Gunakan satu replika, matikan Serverless/sleep, dan hentikan program lain dengan token sama agar polling tidak konflik. Tidak perlu domain, port, healthcheck HTTP, atau perintah start tambahan.
6. Dari akun pemilik, kirim /start di chat pribadi bot dan tekan Netflix. /stop menghentikan penerusan. Setelah restart atau redeploy tekan Netflix lagi.

Bot mengirim /start atas nama bot sendiri. Balasan yang bisa diteruskan akan dikirim ke pemilik. Tidak membaca chat akun pribadi, tidak menjalankan tombol callback bot lain dan tidak meneruskan konten terlindungi. Tautan langsung membuka percakapan terpisah. Jika tidak muncul profil, cek OWNER_ID dan log deployment. Jika profil muncul tetapi tujuan tidak menjawab, cek pengaturan kedua bot.
