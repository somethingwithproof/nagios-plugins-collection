<!--
SPDX-FileCopyrightText: 2026 Thomas Vincent <thomasvincent@gmail.com>
SPDX-License-Identifier: Apache-2.0
-->

# Nagios Plugins Collection

[![CI](https://github.com/somethingwithproof/nagios-plugins-collection/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/somethingwithproof/nagios-plugins-collection/actions/workflows/ci.yml)
[![Quality Gate](https://sonarcloud.io/api/project_badges/measure?project=somethingwithproof_nagios-plugins-collection&metric=alert_status)](https://sonarcloud.io/summary/new_code?id=somethingwithproof_nagios-plugins-collection)
[![codecov](https://codecov.io/gh/somethingwithproof/nagios-plugins-collection/branch/main/graph/badge.svg)](https://codecov.io/gh/somethingwithproof/nagios-plugins-collection)
[![Release](https://img.shields.io/github/v/release/somethingwithproof/nagios-plugins-collection)](https://github.com/somethingwithproof/nagios-plugins-collection/releases)
[![Python](https://img.shields.io/python/required-version-toml?tomlFilePath=https://raw.githubusercontent.com/somethingwithproof/nagios-plugins-collection/main/pyproject.toml)](../../../pyproject.toml)
[![License](https://img.shields.io/badge/license-Apache--2.0-blue)](../../../LICENSE)
[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/somethingwithproof/nagios-plugins-collection/badge)](https://scorecard.dev/viewer/?uri=github.com/somethingwithproof/nagios-plugins-collection)

**Languages:** [English](../../../README.md) · [Deutsch](../de/README.md) · [Español](../es/README.md) · [Français](../fr/README.md) · [Italiano](../it/README.md) · [Português (BR)](../pt-BR/README.md) · [Nederlands](../nl/README.md) · [Русский](../ru/README.md) · [Українська](../uk/README.md) · [日本語](../ja/README.md) · [한국어](../ko/README.md) · [简体中文](../zh-CN/README.md) · [繁體中文](../zh-TW/README.md) · [العربية](../ar/README.md) · [हिन्दी](../hi/README.md) · [Polski](../pl/README.md) · [Türkçe](../tr/README.md) · [Svenska](../sv/README.md) · **Tiếng Việt** · [Bahasa Indonesia](../id/README.md)

<details><summary>More languages (25 African &amp; Asian locales)</summary>

[Afrikaans](../af-ZA/README.md) · [አማርኛ](../am-ET/README.md) · [العربية (مصر)](../ar-EG/README.md) · [العربية (المغرب)](../ar-MA/README.md) · [বাংলা](../bn/README.md) · [فارسی](../fa/README.md) · [Filipino](../fil/README.md) · [Français (Maroc)](../fr-MA/README.md) · [Français (Sénégal)](../fr-SN/README.md) · [Hausa](../ha-NG/README.md) · [עברית](../he/README.md) · [Igbo](../ig-NG/README.md) · [Malagasy](../mg-MG/README.md) · [मराठी](../mr/README.md) · [Bahasa Melayu](../ms/README.md) · [Kinyarwanda](../rw-RW/README.md) · [Soomaali](../so-SO/README.md) · [Kiswahili](../sw-KE/README.md) · [தமிழ்](../ta/README.md) · [తెలుగు](../te/README.md) · [ไทย](../th/README.md) · [اردو](../ur/README.md) · [isiXhosa](../xh-ZA/README.md) · [Yorùbá](../yo-NG/README.md) · [isiZulu](../zu-ZA/README.md)

</details>

Một bộ sưu tập các trình kiểm tra giám sát bằng Python đi kèm điểm vào dòng lệnh cho dịch vụ web, cơ sở dữ liệu, DNS, chứng chỉ số, hạ tầng và tài nguyên đám mây. Bản triển khai của từng plugin tự định nghĩa các tùy chọn, ngữ nghĩa kết quả và các phụ thuộc tùy chọn của nó.

## Các điểm vào hiện có

Các tên dưới đây được khai báo trong [pyproject.toml](../../../pyproject.toml) và có các tệp mã nguồn tương ứng:

| Lệnh | Triển khai |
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

Hãy đọc `--help` và mã triển khai của từng trình kiểm tra trước khi cấu hình ngưỡng cảnh báo. Không nên mặc định rằng hành vi về JSON, thời gian chờ (timeout), dữ liệu hiệu năng và xác thực là giống nhau ở mọi plugin.

## Cài đặt từ mã nguồn

Tệp kê khai yêu cầu Python >=3.11,<3.15. [packaging/platform-support.json](../../../packaging/platform-support.json) ghi nhận các nền tảng chạy và đóng gói đã được rà soát. Từ bản sao mã nguồn này:

```bash
uv sync --locked --all-extras
uv run check_tls_expiry --help
```

`uv sync` cài đặt các phụ thuộc đã khóa phiên bản, các công cụ phát triển và dự án vào `.venv/`; sử dụng `uv sync --locked --no-dev --extra aws` (ví dụ) cho môi trường chỉ để chạy. Các phần mở rộng (extras) khả dụng được định nghĩa trong tệp kê khai; chỉ cài đặt những tích hợp bạn cần. Hướng dẫn cài đặt từ mã nguồn được trình bày mà không khẳng định việc phát hành lên kho gói (package index).

## Tương thích và vận hành

Để chạy các trình kiểm tra trên Kubernetes hoặc Nomad, hãy sử dụng Helm chart tại [charts/nagios-plugins-collection](../../../charts/nagios-plugins-collection) hoặc job tại [deploy/nomad](../../../deploy/nomad); [hướng dẫn cài đặt](../../../docs/source/installation.rst#containers-and-kubernetes) có đầy đủ ví dụ cho Helm và Nomad, bao gồm cả việc cung cấp bí mật từ Kubernetes Secret hoặc Nomad Variable.

Tham khảo [MIGRATION.md](../../../MIGRATION.md) để xem ghi chú chuyển đổi trước đây, nhưng hãy kiểm tra lại tên lệnh và các tùy chọn đối chiếu với bản mã nguồn này. Việc thay đổi phiên bản Python, bổ sung type hint hay cấu hình CI không đảm bảo hành vi không đổi đối với mọi trình kiểm tra cũ. Các dịch vụ bên ngoài và công cụ nền tảng phải sẵn sàng cho trình kiểm tra đang chạy.

## Bản địa hóa

Trợ giúp CLI dùng chung và các thông báo chẩn đoán hỗ trợ 48 ngôn ngữ/vùng (`en`, `de`, `es`, `fr`, `it`, `pt-BR`, `nl`, `ru`, `uk`, `ja`, `ko`, `zh-CN`, `zh-TW`, `ar`, `hi`, `pl`, `tr`, `sv`, `vi`, `id`, `af-ZA`, `am-ET`, `ar-EG`, `ar-MA`, `fr-MA`, `fr-SN`, `ha-NG`, `ig-NG`, `mg-MG`, `rw-RW`, `so-SO`, `sw-KE`, `xh-ZA`, `yo-NG`, `zu-ZA`, `bn`, `fa`, `he`, `mr`, `ta`, `te`, `th`, `ur`, `ms`, `fil`, `bs`, `hr`, `sr`) bằng các danh mục đi kèm được nạp qua thư viện chuẩn. Thứ tự phân giải kiểm tra `--lang`, sau đó đến `LC_ALL`, `LC_MESSAGES` và `LANG`, rồi dự phòng về `en`. Các tiền tố trạng thái Nagios (`OK`, `WARNING`, `CRITICAL`, `UNKNOWN`), dữ liệu hiệu năng và các khóa JSON vẫn giữ nguyên trên mọi ngôn ngữ.

## Phát triển

Các bài kiểm thử và cấu hình công cụ nằm trong [pyproject.toml](../../../pyproject.toml), [uv.lock](../../../uv.lock) và [quy trình CI](../../../.github/workflows/ci.yml); chạy kiểm thử bằng `uv run pytest`. Tài liệu này không đưa ra cam kết về tỷ lệ bao phủ cố định, kiểm tra kiểu nghiêm ngặt toàn cục hay chứng nhận chuỗi cung ứng.

## Bảo mật và giấy phép

Xem [SECURITY.md](../../../SECURITY.md). Mã nguồn sử dụng [giấy phép Apache-2.0](../../../LICENSE). [packaging/license-policy.json](../../../packaging/license-policy.json) ghi nhận chính sách giấy phép cho các phụ thuộc.
