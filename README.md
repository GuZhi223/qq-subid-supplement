# QQ SubID 补充表

[下载 JSON](https://raw.githubusercontent.com/GuZhi223/qq-subid-supplement/main/supplemental/qqdecoder.json) · [上游数据：CattaFish/qqDecoder](https://github.com/CattaFish/qqDecoder/blob/main/data/qq_subid_map.json)

按 SubID 查找公开记录中的完整版本，适合作为已有映射的补充。键为十进制 SubID 字符串，值包含 `platform`、`version`，有桌面架构信息时还包含 `architecture`。

只保留来源中平台和完整版本唯一、架构无明显冲突的记录。此表没有独立核验安装包，不用市场名推导安卓渠道，也不收录下载地址、会话信息或安装包。

GitHub Actions 每天 UTC 03:43、15:43（北京时间 11:43、23:43）检查上游。仅数据变化时提交；获取或解析失败保留上次结果。也可手动运行 `Sync QQ SubID supplement`。

本地复现（Python 3 标准库）：

```sh
python3 -B -m unittest discover -s tests -v
python3 -B scripts/sync_qqdecoder.py
```
