# Open-Box 手机隐私上报屏蔽规则集（A 级）

自动同步自不翻车 [用 OpenWrt 屏蔽手机隐私上传](https://bufanche.com/guides/openwrt-block-phone-telemetry/) 的 **A 级（纯统计/遥测/广告上报）** 域名清单及 4 条运营商兜底 IP。

## 生成文件

- `bufanche-telemetry-A.list`：通用规则集（`DOMAIN-SUFFIX` + `IP-CIDR,no-resolve`），Open-Box 的 `sing-box` / `mihomo` 双内核均支持。
- `bufanche-telemetry-A.json`：sing-box 规则集源码（version 2）。

## 在 Open-Box 中使用

1. 规则集直链：
   ```text
   https://raw.githubusercontent.com/SimonHon520/openbox-rules/main/bufanche-telemetry-A.list
   ```
   （如拉取超时，可在前面加 `https://ghfast.top/` 或改用 `https://cdn.jsdelivr.net/gh/SimonHon520/openbox-rules@main/bufanche-telemetry-A.list`）
2. 进入 Open-Box 面板 → **设置 → 目标分流 → 新建站点集**。
3. 在 **规则集链接** 中填入上述直链，出站策略选 **拒绝**，并将该站点集**移至最顶部**。

## 自动更新

仓库内置 GitHub Actions（`.github/workflows/update-ruleset.yml`）：
- 每周一北京时间 10:00 自动检查上游清单，有变化时自动重新生成并提交。
- 也可以随时进入仓库顶部 **Actions → Update Privacy Blocklist Ruleset → Run workflow** 手动触发更新。

## 许可说明

上游清单包含 HaGeZi DNS Blocklists 条目，按 GPL-3.0 协议提供。
