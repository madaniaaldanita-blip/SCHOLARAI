# Laporan Evaluasi & Setup FigCraft MCP

## 1. Ringkasan Eksekutif
Berdasarkan investigasi terhadap repositori resmi [`storytold/figcraft`](https://github.com/storytold/figcraft), FigCraft memang mendukung integrasi arsitektur **Model Context Protocol (MCP)** melalui binary `figcraft-cli` (`figcraft-cli mcp`) dengan dua mode eksekusi:
- **Headless Mode**: Engine desain berjalan in-process/headless untuk manipulasi dokumen `.figcraft`.
- **Attached Mode**: Menghubungkan MCP ke instance aplikasi desktop FigCraft yang sedang aktif untuk visualisasi real-time.

Namun, pada saat dilakukan pemindaian menyeluruh di lingkungan sistem Windows lokal saat ini, binary aplikasi desktop FigCraft maupun `figcraft-cli` **belum terdeteksi/belum terinstal**.

---

## 2. Hasil Pemeriksaan Sistem Lokal Windows

| Komponen | Status | Hasil Pemeriksaan |
| :--- | :--- | :--- |
| **Path Executable (`where.exe figcraft`)** | ❌ Tidak Ditemukan | Tidak ada binary `figcraft` pada Environment `PATH`. |
| **Path CLI (`where.exe figcraft-cli`)** | ❌ Tidak Ditemukan | Tidak ada binary `figcraft-cli` pada Environment `PATH`. |
| **Proses Berjalan (`Get-Process *figcraft*`)** | ❌ Tidak Aktif | Tidak ada proses FigCraft yang sedang berjalan di memori. |
| **Penyimpanan Lokal & Cargo Bin** | ❌ Tidak Ditemukan | Dipindai di `D:\`, `Downloads`, `Desktop`, dan `.cargo\bin`. |
| **Rust Toolchain (`cargo`, `rustc`)** | ❌ Belum Terpasang | Tidak tersedia untuk build dari source langsung di mesin ini. |

---

## 3. Evaluasi Dukungan MCP di Antigravity
Antigravity mendukung integrasi server MCP berbasis stdio (Standard Input/Output) yang dapat didefinisikan pada konfigurasi plugin/MCP kustom:
```json
{
  "mcpServers": {
    "figcraft": {
      "command": "<path_ke_figcraft-cli.exe>",
      "args": ["mcp"]
    }
  }
}
```
*Catatan: Konfigurasi ini membutuhkan path absolut binary `figcraft-cli.exe` yang valid.*

---

## 4. Status Pengujian (Item 7 s/d 10)
Pengujian eksekusi berikut belum dapat dijalankan secara mekanis hingga binary `figcraft-cli.exe` tersedia di sistem:
- [ ] Uji koneksi Headless Mode (`figcraft-cli mcp`).
- [ ] Uji koneksi Attached Mode ke GUI yang aktif.
- [ ] Pembuatan Frame, Text, Rectangle, penyesuaian warna.
- [ ] Penyimpanan dan verifikasi editabilitas file native `.figcraft`.

---

## 5. Tindakan yang Diperlukan untuk Melanjutkan
Agar integrasi MCP dan manipulasi file `.figcraft` secara langsung dapat segera diaktifkan:
1. **Penyediaan Binary**: Mohon unduh binary Windows `figcraft.exe` dan `figcraft-cli.exe` dari release resmi `storytold/figcraft`, atau letakkan di salah satu folder (misal `D:\TA\tools\` atau path pilihan Anda).
2. **Kirim Lokasi Path**: Beritahukan lokasi path file `.exe` tersebut kepada AI agent.
3. **Konfigurasi & Pengujian**: Agent akan segera mengonfigurasikan MCP stdio, melakukan uji coba attached/headless mode, serta menghasilkan komponen UI/UX native `.figcraft` yang dapat diedit langsung.

