# Push ke GitHub - Digital Reputation Dashboard

## Langkah-langkah Push ke GitHub

### 1. Buat Repository Baru di GitHub

Buka https://github.com/new dan buat repository baru dengan nama: **digital-reputation-dashboard**

**PENTING:** 
- ❌ JANGAN centang "Add a README file"
- ❌ JANGAN centang "Add .gitignore"  
- ❌ JANGAN centang "Choose a license"
- Biarkan repository kosong

### 2. Tambahkan Remote dan Push

Setelah repository dibuat, jalankan commands berikut:

```bash
# Ganti USERNAME dengan username GitHub Anda
git remote add origin https://github.com/USERNAME/digital-reputation-dashboard.git

# Atau jika menggunakan SSH:
# git remote add origin git@github.com:USERNAME/digital-reputation-dashboard.git

# Push ke GitHub
git branch -M main
git push -u origin main
```

### 3. Verifikasi

Buka repository di GitHub untuk memastikan semua file sudah ter-push dengan benar.

---

## Untuk Push Perubahan Selanjutnya

Setiap kali ada perubahan, jalankan:

```bash
# 1. Cek status perubahan
git status

# 2. Tambahkan perubahan
git add .

# 3. Commit dengan pesan yang jelas
git commit -m "Deskripsi perubahan"

# 4. Push ke GitHub
git push
```

---

## Tips

- **Commit message yang baik**: Gunakan pesan yang deskriptif
  - ✅ "Add search animation to Discover page"
  - ✅ "Fix mobile sidebar responsiveness"
  - ❌ "update" atau "fix"

- **Commit sering**: Commit setiap ada perubahan signifikan, jangan tunggu terlalu banyak perubahan

- **Pull sebelum Push**: Jika bekerja dari multiple devices, selalu `git pull` dulu sebelum mulai coding

---

## Current Status

✅ Git repository sudah di-init  
✅ Initial commit sudah dibuat  
✅ .gitignore sudah ditambahkan  
⏳ Menunggu remote repository dibuat di GitHub
