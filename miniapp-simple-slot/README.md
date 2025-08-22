# Mini Slots (Simple, No Stars)

Versi sederhana Mini Apps game slot untuk Telegram. **Tidak** ada pembayaran Stars, cocok untuk build gameplay dulu.

## Struktur
```
miniapp-simple-slot/
├─ backend/
│  ├─ main.py
│  └─ requirements.txt
└─ web/
   ├─ index.html
   ├─ styles.css
   └─ app.js
```

## Cara Jalan (Lokal)
1. **Jalankan backend**
   ```bash
   cd backend
   pip install -r requirements.txt
   uvicorn main:app --host 0.0.0.0 --port 8000
   ```

2. **Jalankan frontend** (contoh pakai Python http server)
   ```bash
   cd ../web
   python -m http.server 5173
   ```

3. Buka `http://localhost:5173` di browser. Pastikan `API_BASE` di `web/app.js` menunjuk ke `http://127.0.0.1:8000` (default).

> Jika dibuka dari dalam Telegram Mini App, `initData` akan otomatis terisi. Untuk uji lokal biasa, backend akan menganggap `user_id=1`.

## Upgrade ke Stars (Nanti)
- Tambahkan endpoint `POST /api/create_invoice`, penanganan `successful_payment`, dan pack di backend.
- Di frontend, gunakan `Telegram.WebApp.openInvoice(link, cb)`.
- Contoh lengkap tersedia pada versi canvas sebelumnya.
