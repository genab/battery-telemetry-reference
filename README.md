# Battery Drain Lab — 离线遥测资料归档 / Offline telemetry reference

**归档状态：停止开发，仅供阅读与离线验证。** 本资料包不是完整的 iOS/iPadOS App、Web 后台或可部署的产品。从原项目的电量观测协议中仅保留 `battery` 数据帧格式，其他协议及运行模块不在本包范围内。

## 包含内容

- `schema/battery-telemetry.schema.json`：JSON Schema Draft 2020-12，只描述已经观测到的电量数据。
- `examples/valid.json`：完全虚构的两条遥测记录，其中一条表示电量未知。
- `tests/invalid.json`、`tests/test_validate.py`：合成反例和离线验证测试。
- `validate.py`：从本地 JSON 读取记录，检查数据结构。不采集、不上传、不控制设备。

## 本地验证

需要 Python 3.11 或更高版本，测试使用 Python 3.12、jsonschema 4.26.0。验证过程不访问网络；依赖尚未安装时先在独立 Python 环境中执行安装。已有依赖缓存或 wheelhouse 时，也可通过 pip 的离线安装选项安装。

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -B validate.py examples/valid.json
python -B -m unittest discover -s tests
```

验证器接受单条 JSON 对象或非空对象数组。格式检查包含标准 UUID、UTC 观测时间及普通有效日历日期（不支持闰秒）。未知电量必须使用 `null`，不能当作 0%；百分比表示剩余电量，不代表电池健康度、容量或真实功率。单条数据结构有效不代表时间序列完整、测量准确或设备安全。

请勿将实际设备编号、账户或个人使用记录放入公共 Issue、PR 或示例。本包没有签名、遥测采集、联网、负载执行、充放电控制、实时温控或自动化能力。若设备出现温度警告或异常发热，应停止使用并按设备厂商安全指引处理。

## 来源和第三方依赖

Schema 摘取自原 Battery Drain Lab 项目中的被动电量遥测分支；验收记录均重新合成，没有携带原仓库提交历史、设备数据或私有部署配置。`jsonschema` 是独立的 MIT 许可第三方 Python 库，需要由使用者自行安装；它及其传递依赖均未打包。本仓库收录的资料、校验脚本和合成示例采用 [MIT 许可证](LICENSE)，可使用、修改或再分发，须保留版权及许可声明。许可不涵盖未发布的原应用或其私有历史。

---

**Archive status: maintenance discontinued. Read-only documentation and offline validation.** This reference is not the original iOS/iPadOS application, web console, or deployable product. It contains only the battery observation branch of the original telemetry protocol.

- `schema/`: the battery observation JSON Schema (Draft 2020-12).
- `examples/`: entirely synthetic observations; no real users or devices.
- `validate.py` and `tests/`: local record validation, alongside synthetic rejection cases.

Use Python 3.11+ and install the dependency in an isolated environment with the commands above. Validation itself is offline. The validator accepts a JSON object or a non-empty array, checks UUIDs and ordinary calendar timestamps (leap seconds are not supported), and never sends telemetry. A valid record does not prove sensor accuracy, safety, or the completeness of a time series. Remaining charge is not battery health, capacity, or measured power. Missing charge is represented by `null`, not zero.

No app, sensing, network transport, workload execution, charging control, or unattended automation is shipped. On a device temperature warning or abnormal heat, stop using the device and follow the hardware manufacturer's safety guidance. Do not upload real device identifiers, account details, or personal telemetry to public issues.

This schema was selected from the original Battery Drain Lab's passive observation format. Fixtures are newly fabricated, not copied from a real session. Prior repository history, operational configuration, and screenshots are excluded. The independent `jsonschema` library is MIT-licensed; neither it nor its transitive dependencies are bundled. The reference material, validator and synthetic fixtures in this repository are released under the [MIT License](LICENSE). You may use, modify and redistribute them while retaining the copyright and permission notice. This does not license the unpublished original application or its private history.
