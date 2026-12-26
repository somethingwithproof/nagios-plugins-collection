<!--
SPDX-FileCopyrightText: 2026 Thomas Vincent <thomasvincent@gmail.com>
SPDX-License-Identifier: Apache-2.0
-->

# Koleksi Pemalam Nagios

[![CI](https://github.com/somethingwithproof/nagios-plugins-collection/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/somethingwithproof/nagios-plugins-collection/actions/workflows/ci.yml)
[![Quality Gate](https://sonarcloud.io/api/project_badges/measure?project=somethingwithproof_nagios-plugins-collection&metric=alert_status)](https://sonarcloud.io/summary/new_code?id=somethingwithproof_nagios-plugins-collection)
[![codecov](https://codecov.io/gh/somethingwithproof/nagios-plugins-collection/branch/main/graph/badge.svg)](https://codecov.io/gh/somethingwithproof/nagios-plugins-collection)
[![Release](https://img.shields.io/github/v/release/somethingwithproof/nagios-plugins-collection)](https://github.com/somethingwithproof/nagios-plugins-collection/releases)
[![Python](https://img.shields.io/python/required-version-toml?tomlFilePath=https://raw.githubusercontent.com/somethingwithproof/nagios-plugins-collection/main/pyproject.toml)](../../../pyproject.toml)
[![License](https://img.shields.io/badge/license-Apache--2.0-blue)](../../../LICENSE)
[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/somethingwithproof/nagios-plugins-collection/badge)](https://scorecard.dev/viewer/?uri=github.com/somethingwithproof/nagios-plugins-collection)

**Languages:** [English](../../../README.md) · [Deutsch](../de/README.md) · [Español](../es/README.md) · [Français](../fr/README.md) · [Italiano](../it/README.md) · [Português (BR)](../pt-BR/README.md) · [Nederlands](../nl/README.md) · [Русский](../ru/README.md) · [Українська](../uk/README.md) · [日本語](../ja/README.md) · [한국어](../ko/README.md) · [简体中文](../zh-CN/README.md) · [繁體中文](../zh-TW/README.md) · [العربية](../ar/README.md) · [हिन्दी](../hi/README.md) · [Polski](../pl/README.md) · [Türkçe](../tr/README.md) · [Svenska](../sv/README.md) · [Tiếng Việt](../vi/README.md) · [Bahasa Indonesia](../id/README.md)

<details><summary>More languages (25 African &amp; Asian locales)</summary>

[Afrikaans](../af-ZA/README.md) · [አማርኛ](../am-ET/README.md) · [العربية (مصر)](../ar-EG/README.md) · [العربية (المغرب)](../ar-MA/README.md) · [বাংলা](../bn/README.md) · [فارسی](../fa/README.md) · [Filipino](../fil/README.md) · [Français (Maroc)](../fr-MA/README.md) · [Français (Sénégal)](../fr-SN/README.md) · [Hausa](../ha-NG/README.md) · [עברית](../he/README.md) · [Igbo](../ig-NG/README.md) · [Malagasy](../mg-MG/README.md) · [मराठी](../mr/README.md) · **Bahasa Melayu** · [Kinyarwanda](../rw-RW/README.md) · [Soomaali](../so-SO/README.md) · [Kiswahili](../sw-KE/README.md) · [தமிழ்](../ta/README.md) · [తెలుగు](../te/README.md) · [ไทย](../th/README.md) · [اردو](../ur/README.md) · [isiXhosa](../xh-ZA/README.md) · [Yorùbá](../yo-NG/README.md) · [isiZulu](../zu-ZA/README.md)

</details>

Koleksi Python bagi semakan pemantauan dengan titik masuk arahan untuk perkhidmatan web, pangkalan data, DNS, sijil, infrastruktur, dan sumber awan. Pelaksanaan setiap pemalam mentakrifkan pilihan, semantik keputusan, dan kebergantungan pilihannya.

## Titik masuk yang tersedia

Nama-nama berikut diisytiharkan dalam [pyproject.toml](../../../pyproject.toml) dan mempunyai fail sumber yang sepadan:

| Arahan | Pelaksanaan |
| --- | --- |
| `check_website_status` | [check_website_status](../../../src/nagios_plugins/plugins/check_website_status.py) |
| `check_component_status` | [check_component_status](../../../src/nagios_plugins/plugins/check_component_status.py) |
| `check_mongodb_health` | [check_mongodb_health](../../../src/nagios_plugins/plugins/check_mongodb_health.py) |
| `check_ro_mounts` | [check_ro_mounts](../../../src/nagios_plugins/plugins/check_ro_mounts.py) |
| `check_tls_expiry` | [check_tls_expiry](../../../src/nagios_plugins/plugins/check_tls_expiry.py) |
| `check_prometheus_query` | [check_prometheus_query](../../../src/nagios_plugins/plugins/check_prometheus_query.py) |
| `check_http_sli` | [check_http_sli](../../../src/nagios_plugins/plugins/check_http_sli.py) |
| `check_dns_health` | [check_dns_health](../../../src/nagios_plugins/plugins/check_dns_health.py) |
| `check_k8s_node_status` | [check_k8s_node_status](../../../src/nagios_plugins/plugins/check_k8s_node_status.py) |
| `check_postgres_replication_lag` | [check_postgres_replication_lag](../../../src/nagios_plugins/plugins/check_postgres_replication_lag.py) |
| `check_queue_depth` | [check_queue_depth](../../../src/nagios_plugins/plugins/check_queue_depth.py) |
| `check_oauth2_token` | [check_oauth2_token](../../../src/nagios_plugins/plugins/check_oauth2_token.py) |
| `check_redis_saturation` | [check_redis_saturation](../../../src/nagios_plugins/plugins/check_redis_saturation.py) |
| `check_log_errors` | [check_log_errors](../../../src/nagios_plugins/plugins/check_log_errors.py) |
| `check_cloud_budget` | [check_cloud_budget](../../../src/nagios_plugins/plugins/check_cloud_budget.py) |
| `check_backup_freshness` | [check_backup_freshness](../../../src/nagios_plugins/plugins/check_backup_freshness.py) |
| `check_aws_cloudwatch` | [check_aws_cloudwatch](../../../src/nagios_plugins/plugins/check_aws_cloudwatch.py) |
| `check_monghealth` | [check_monghealth](../../../src/nagios_plugins/plugins/check_monghealth.py) |
| `check_hadoop` | [check_hadoop](../../../src/nagios_plugins/plugins/check_hadoop.py) |
| `check_dig` | [check_dig](../../../src/nagios_plugins/plugins/check_dig.py) |
| `check_jobs` | [check_jobs](../../../src/nagios_plugins/plugins/check_jobs.py) |

Baca `--help` dan pelaksanaan setiap semakan sebelum mengkonfigurasi ambang. Kelakuan JSON, tamat masa, data prestasi, dan pengesahan tidak seharusnya dianggap sama bagi setiap pemalam.

## Pasang daripada sumber

Manifes memerlukan Python >=3.11,<3.15. [packaging/platform-support.json](../../../packaging/platform-support.json) merekodkan sasaran masa jalan dan pempakejan yang disemak. Daripada salinan ini:

```bash
uv sync --locked --all-extras
uv run check_tls_expiry --help
```

`uv sync` memasang kebergantungan yang dikunci, alat pembangunan dan projek ke dalam `.venv/`; gunakan `uv sync --locked --no-dev --extra aws` (sebagai contoh) untuk persekitaran masa jalan sahaja. Tambahan yang tersedia ditakrifkan dalam manifes; pasang hanya penyepaduan yang anda perlukan. Pemasangan sumber ditunjukkan tanpa mendakwa penerbitan indeks pakej.

## Keserasian dan operasi

Untuk menjalankan semakan pada Kubernetes atau Nomad, gunakan carta Helm dalam [charts/nagios-plugins-collection](../../../charts/nagios-plugins-collection) atau tugasan dalam [deploy/nomad](../../../deploy/nomad); [panduan pemasangan](../../../docs/source/installation.rst#containers-and-kubernetes) mempunyai contoh Helm dan Nomad yang lengkap, termasuk rahsia yang dibekalkan daripada Kubernetes Secret atau Nomad Variable.

Gunakan [MIGRATION.md](../../../MIGRATION.md) untuk nota penghijrahan sejarah, tetapi sahkan nama arahan dan pilihan berbanding salinan ini. Perubahan versi Python, petunjuk jenis, atau konfigurasi CI tidak membuktikan kelakuan yang tidak berubah bagi setiap semakan warisan. Perkhidmatan luaran dan alat platform mesti tersedia untuk semakan yang dijalankan.

## Penyetempatan

Bantuan CLI kongsi dan mesej diagnostik menyokong 48 lokal (`en`, `de`, `es`, `fr`, `it`, `pt-BR`, `nl`, `ru`, `uk`, `ja`, `ko`, `zh-CN`, `zh-TW`, `ar`, `hi`, `pl`, `tr`, `sv`, `vi`, `id`, `af-ZA`, `am-ET`, `ar-EG`, `ar-MA`, `fr-MA`, `fr-SN`, `ha-NG`, `ig-NG`, `mg-MG`, `rw-RW`, `so-SO`, `sw-KE`, `xh-ZA`, `yo-NG`, `zu-ZA`, `bn`, `fa`, `he`, `mr`, `ta`, `te`, `th`, `ur`, `ms`, `fil`, `bs`, `hr`, `sr`) menggunakan katalog tergabung yang dimuatkan oleh stdlib. Penyelesaian menyemak `--lang`, kemudian `LC_ALL`, `LC_MESSAGES`, dan `LANG`, berbalik kepada `en`. Awalan status Nagios (`OK`, `WARNING`, `CRITICAL`, `UNKNOWN`), data prestasi, dan kunci JSON kekal tidak berubah merentas semua lokal.

## Pembangunan

Ujian dan konfigurasi alat terletak dalam [pyproject.toml](../../../pyproject.toml), [uv.lock](../../../uv.lock), dan [aliran kerja CI](../../../.github/workflows/ci.yml); jalankan ujian dengan `uv run pytest`. Tiada peratusan liputan tetap, kejayaan semakan jenis ketat sejagat, atau pensijilan rantaian bekalan didakwa di sini.

## Keselamatan dan lesen

Lihat [SECURITY.md](../../../SECURITY.md). Sumber menggunakan [lesen Apache-2.0](../../../LICENSE). [packaging/license-policy.json](../../../packaging/license-policy.json) merekodkan dasar lesen kebergantungan.
