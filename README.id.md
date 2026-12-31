# kvemo

[![check](https://github.com/karsawave/kvemo/actions/workflows/check.yml/badge.svg)](https://github.com/karsawave/kvemo/actions/workflows/check.yml)
[![release](https://img.shields.io/github/v/release/karsawave/kvemo)](https://github.com/karsawave/kvemo/releases)
[![license: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

[English](README.md) · **Bahasa Indonesia**

kvemo (Karsa Wave Memory) adalah memori audit kode. kvemo membaca laporan audit yang sudah tersimpan di proyek Anda, dari [kwav](https://github.com/karsawave/kwav) atau alat lain, lalu menunjukkan temuan yang masih terbuka dan sejak kapan, yang sudah diperbaiki, yang muncul lagi, dan risiko diterima yang hampir kedaluwarsa.

kvemo hanya membaca dan bekerja lokal: tanpa database, tanpa embedding, tanpa jaringan. Penyimpanannya adalah laporan di repo Anda.

## Contoh hasil

```
Laporan: 4, all-2026-10-01.md sampai all-2026-12-20.md
Terbuka 6 · Muncul lagi 1 · Diperbaiki 5 · Tidak terlihat 1 · Diterima 1

Muncul lagi
- [CRITICAL] SEC-13 invoice.php: IDOR di endpoint invoice, muncul lagi sejak 2026-12-20
Terbuka (paling parah, lalu paling lama)
- [HIGH] SEC-17 profile.php: Form ganti email tanpa token CSRF, sejak 2026-10-01
Langkah berikutnya: perbaiki lagi SEC-13 dan tambahkan test-nya.
```

## Pasang

Claude Code, sudah termasuk subagent `kvemo-historian`:

```
/plugin marketplace add karsawave/kvemo
/plugin install kvemo@kvemo
```

Dari hasil clone, atau untuk agent lain, salin `skills/kvemo` ke folder yang dibaca agent Anda (`~/.claude/skills/`, `~/.agents/skills/`). Untuk Claude Code, salin juga `agents/kvemo-historian.md` ke `~/.claude/agents/`.

Untuk Claude.ai, unduh `kvemo.skill` dari [Releases](https://github.com/karsawave/kvemo/releases) lalu unggah di Settings, Skills.

Butuh Python 3.8 atau lebih baru, tanpa paket tambahan, dan laporan audit yang tersimpan: dari kwav 1.1.0 atau lebih baru, atau dengan [format di bawah](#laporan-dari-alat-lain). kwav sendiri tidak harus terpasang.

## Pakai

```
/kvemo             ringkasan
/kvemo SEC-13      linimasa satu ID temuan
/kvemo src/api     temuan di path yang cocok
```

Pertanyaan biasa juga bisa: "temuan mana yang muncul lagi?" Kalau kwav terpasang, `/kwav riwayat` hasilnya sama. Agent atau skill lain bisa menjalankan subagent `kvemo-historian`. Skripnya bisa dijalankan sendiri:

```
python -I skills/kvemo/scripts/history.py <proyek> [--find TEKS | --all] [--reports FOLDER]
```

## Laporan dari alat lain

Beri nama file `<nama>-YYYY-MM-DD.md` atau `YYYY-MM-DD-<nama>.md`, lalu tulis tiap temuan seperti ini:

```
[HIGH] AUTH-7 Token lemah
Lokasi: src/auth.py:4

Diperbaiki
- AUTH-7 Token lemah (src/auth.py)
```

Simpan di `docs/audit/`, atau pakai `--reports`. Tiap `<nama>` punya riwayat sendiri, jadi satu alat tidak pernah menutup temuan alat lain. Aturan lengkapnya ada di [SKILL.md](skills/kvemo/SKILL.md#report-format).

## Arti status

| Status | Arti |
|---|---|
| terbuka (`open`) | ada di laporan terakhir yang mencakupnya |
| muncul lagi (`regressed`) | pernah tercatat diperbaiki, lalu dilaporkan lagi |
| diperbaiki (`fixed`) | tercatat di "Diperbaiki" atau "Diperbaiki sejak laporan terakhir" |
| tidak terlihat (`not seen`) | tidak ada di laporan penuh berikutnya dari sumber yang sama, tapi tidak pernah tercatat diperbaiki |
| diterima (`accepted`) | tercatat di "Diterima" |

Satu temuan adalah satu ID di satu file. ID yang digabung di laporan dihitung sebagai satu selama riwayatnya sama. Riwayat menunjukkan apa yang dilaporkan audit. Hanya audit baru yang memeriksa kodenya.

## Skill terkait

kvemo bisa dipakai sendiri. Skill lain dari keluarga yang sama ini opsional, masing-masing di repo sendiri:

| Skill | Kegunaan |
|---|---|
| [kwav](https://github.com/karsawave/kwav) | Mengaudit seluruh proyek atau satu bidang, lalu menyimpan laporan |
| [kvgate](https://github.com/karsawave/kvgate) | Verdict atas perubahan sebelum merge atau deploy |
| [kvmap](https://github.com/karsawave/kvmap) | Apa saja yang terkena perubahan sebuah fungsi atau file |
| [GuShot](https://github.com/karsawave/gushot) | Screenshot untuk buku panduan |
| [kvidi](https://github.com/karsawave/kvidi) | Video, demo aplikasi, dan tutorial |
| [kvarti](https://github.com/karsawave/kvarti) | Artikel untuk blog atau website, dengan metadata SEO dan GEO |

## Kredit

Ide riwayat versi dan penanda item usang berasal dari [memora](https://github.com/agentic-box/memora) (MIT). kvemo tidak memuat kodenya. Untuk memori agent secara umum, pakai memora.

## Berkontribusi

Aturan kerja dan perintah test ada di [AGENTS.md](AGENTS.md). Bug dan ide masuk ke [issues](https://github.com/karsawave/kvemo/issues/new/choose). Perubahan per versi: [CHANGELOG.md](CHANGELOG.md).

## Lisensi

[MIT](LICENSE)
