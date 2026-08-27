# Tuya SmartMeter

[![HACS validation](https://github.com/Liton-8/Tuya-SmartMeter/actions/workflows/validate.yml/badge.svg)](https://github.com/Liton-8/Tuya-SmartMeter/actions/workflows/validate.yml)
[![GitHub release](https://img.shields.io/github/v/release/Liton-8/Tuya-SmartMeter)](https://github.com/Liton-8/Tuya-SmartMeter/releases)
[![License](https://img.shields.io/github/license/Liton-8/Tuya-SmartMeter)](LICENSE)

适用于 Home Assistant 的 TY52-2068 双向涂鸦智能电表云端集成。

这款电表的局域网协议只提供正向/反向累计电量，实时数据封装在涂鸦云端
`real_time_data`（DP 120）中。本集成通过涂鸦云 API 获取并解码：

- 电压
- 电流
- 有功功率
- 电网频率
- 功率因数
- 功率流向（云端返回时）
- 正向累计用电量
- 反向累计用电量

云端获取间隔可以在 Home Assistant 集成选项中设置为 **10–3600 秒**。

抓包确认涂鸦 App 会通过局域网向 **DP 44 写入 `online`**，随后电表才持续
上报 DP 120。填写电表局域网地址和 Local Key 后，本集成可以自动执行同样
的刷新操作；刷新间隔同样可设置为 **10–3600 秒**，默认 30 秒。关闭“启用
本地实时刷新”开关后，集成不会建立本地连接，已保存的 IP 和 Local Key
可以保留供以后重新启用。

## HACS 安装

[![Open your Home Assistant instance and open this repository inside HACS.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=Liton-8&repository=Tuya-SmartMeter&category=integration)

在项目尚未进入 HACS 默认仓库前：

1. 打开 HACS。
2. 进入右上角菜单 → **自定义存储库**。
3. 添加：

   ```text
   https://github.com/Liton-8/Tuya-SmartMeter
   ```

4. 类别选择 **集成**。
5. 搜索并下载 **Tuya SmartMeter**。
6. 重启 Home Assistant。

也可以手动把 `custom_components/tuya_cloud_meter` 复制到 Home Assistant 的
`/config/custom_components/` 下。

## 涂鸦云准备

1. 登录 [涂鸦 IoT 开发平台](https://iot.tuya.com/)。
2. 创建云开发项目，选择设备实际所在的数据中心。
3. 关联拥有电表的“涂鸦智能”或 Smart Life App 账号。
4. 确保项目已订阅 **IoT Core**，并具有 **Query Properties**
   (`device:get:shadow`) 权限。集成会读取：

   ```text
   GET /v2.0/cloud/thing/{device_id}/shadow/properties
   ```
5. 记录：
   - Access ID / Client ID
   - Access Secret / Client Secret
   - TY52 电表的 Device ID

如果 LocalTuya 已配置过涂鸦云项目，可以复用同一项目的 Access ID 和
Access Secret。

## Home Assistant 配置

进入：

```text
设置 → 设备与服务 → 添加集成 → Tuya SmartMeter
```

输入云项目凭据、Device ID，选择数据中心并设置初始获取频率。若要自动维持
实时数据，还需要填写电表局域网地址（例如 `10.10.10.11`）和 Local Key。

修改云端获取频率或本地实时刷新频率：

```text
设置 → 设备与服务 → Tuya SmartMeter → 配置
```

修改后集成自动重载，无需重启。开关关闭后会立即停止定时发送 DP 44。建议
实时刷新频率从 30 秒开始；测试时可将
云端获取频率设为 10 秒，稳定后再调回 30 秒。

电表恢复出厂设置或重新配网后，Device ID 和 Local Key 可能改变。可以在同一
设置页面直接修改设备 ID、IP 和 Local Key，无需删除并重新添加集成。集成会
验证新设备 ID，同时保留原有 HA 实体、历史统计和仪表盘引用。

配置本地刷新后，设备页面还会出现“刷新实时数据”按钮。按下按钮会立即写入
`DP 44 = online`，等待约 2 秒后主动查询一次云端状态。

## 支持的数据中心

- 中国
- 美国西部、美国东部
- 欧洲中部、欧洲西部
- 印度
- 新加坡

## 与 Tuya Local 配合

本集成同时提供云端正向/反向累计电量。未启用本地刷新时，可以保留 Tuya
Local 的本地累计电量实体用于交叉核对。启用本地刷新后，本集成会短暂连接
电表的 6668 端口；部分设备仅允许一个本地客户端，可能导致 Tuya Local
短暂重连。

## 故障排除

- **凭据或权限无效**：核对 Access ID/Secret、API 权限和数据中心。
- **没有 real_time_data**：确认云项目关联的是拥有该电表的 App 账号。
- **本地刷新失败**：核对电表 IP、Local Key、协议版本以及 HA 到电表的网络。
- **请求过于频繁**：在集成“配置”中增大获取间隔。
- **集成搜索不到**：确认文件路径为
  `/config/custom_components/tuya_cloud_meter/manifest.json`，然后重启 HA。

更多步骤见 [安装说明](安装说明.md)。问题请提交到
[GitHub Issues](https://github.com/Liton-8/Tuya-SmartMeter/issues)。

## 发布新版本

1. 更新 `manifest.json` 中的 `version`。
2. 更新 `CHANGELOG.md`。
3. 推送代码并确认 HACS、Hassfest、Ruff 三项 Actions 通过。
4. 创建与 manifest 版本一致的 GitHub Release，例如 `v1.0.0`。

HACS 会自动向用户展示最近的 GitHub Releases。

## License

Apache License 2.0
