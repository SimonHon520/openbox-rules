#!/usr/bin/env python3
"""
从不翻车 (bufanche.com) 拉取最新 A 级手机隐私上报屏蔽清单，
生成适用于 Open-Box / sing-box / mihomo 的规则集文件。
"""

import argparse
import ipaddress
import json
import re
import sys
import urllib.request
from pathlib import Path

DOMAINS_URL = "https://bufanche.com/downloads/privacy-blocklist/domains-A.txt"
IPS_URL = "https://bufanche.com/downloads/privacy-blocklist/ip-list.txt"
SOURCE_GUIDE = "https://bufanche.com/guides/openwrt-block-phone-telemetry/"

DOMAIN_RE = re.compile(
    r"^(?=.{1,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+(?:[a-z]{2,63}|xn--[a-z0-9-]{2,59})$"
)
MIN_EXPECTED_DOMAINS = 50


def fetch_text(url: str) -> str:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (compatible; OpenBox-Ruleset-Updater/1.0)"
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        if resp.status != 200:
            raise RuntimeError(f"HTTP {resp.status} when fetching {url}")
        return resp.read().decode("utf-8")


def parse_domains(raw: str) -> list[str]:
    seen: set[str] = set()
    domains: list[str] = []
    for line in raw.splitlines():
        item = line.split("#", 1)[0].strip().lower().rstrip(".")
        if not item:
            continue
        if not DOMAIN_RE.match(item):
            raise ValueError(f"发现异常域名条目，中止更新以避免污染规则集: {item!r}")
        if item not in seen:
            seen.add(item)
            domains.append(item)
    if len(domains) < MIN_EXPECTED_DOMAINS:
        raise ValueError(
            f"域名数量过少 ({len(domains)} < {MIN_EXPECTED_DOMAINS})，疑似上游页面异常，中止更新"
        )
    return domains


def parse_ips(raw: str) -> list[str]:
    seen: set[str] = set()
    cidrs: list[str] = []
    for line in raw.splitlines():
        item = line.split("#", 1)[0].strip()
        if not item:
            continue
        net = ipaddress.ip_network(item, strict=False)
        cidr = str(net)
        if cidr not in seen:
            seen.add(cidr)
            cidrs.append(cidr)
    return cidrs


def write_list(path: Path, domains: list[str], cidrs: list[str]) -> None:
    lines = [
        f"# 来源: 不翻车 bufanche.com 手机隐私上传屏蔽清单 A 级 ({len(domains)} 条域名 + {len(cidrs)} 条兜底 IP)",
        f"# 说明页: {SOURCE_GUIDE}",
        "# 许可: 含 HaGeZi native tracker (GPL-3.0) 条目",
    ]
    lines.extend(f"DOMAIN-SUFFIX,{d}" for d in domains)
    lines.extend(f"IP-CIDR,{c},no-resolve" for c in cidrs)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_singbox_json(path: Path, domains: list[str], cidrs: list[str]) -> None:
    rule: dict[str, list[str]] = {"domain_suffix": domains}
    if cidrs:
        rule["ip_cidr"] = cidrs
    payload = {
        "version": 2,
        "rules": [rule],
    }
    path.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="更新不翻车 A 级隐私屏蔽规则集")
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="输出目录（默认仓库根目录）",
    )
    parser.add_argument("--domains-file", type=Path, help="可选：使用本地 domains-A.txt 测试")
    parser.add_argument("--ips-file", type=Path, help="可选：使用本地 ip-list.txt 测试")
    args = parser.parse_args()

    domains_raw = (
        args.domains_file.read_text(encoding="utf-8")
        if args.domains_file
        else fetch_text(DOMAINS_URL)
    )
    ips_raw = (
        args.ips_file.read_text(encoding="utf-8")
        if args.ips_file
        else fetch_text(IPS_URL)
    )

    domains = parse_domains(domains_raw)
    cidrs = parse_ips(ips_raw)

    args.out_dir.mkdir(parents=True, exist_ok=True)
    list_path = args.out_dir / "bufanche-telemetry-A.list"
    json_path = args.out_dir / "bufanche-telemetry-A.json"

    write_list(list_path, domains, cidrs)
    write_singbox_json(json_path, domains, cidrs)

    print(f"已更新规则集: {len(domains)} 条域名 + {len(cidrs)} 条 IP")
    print(f"  - {list_path}")
    print(f"  - {json_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
