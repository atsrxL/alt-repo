# atsrxL Apps

个人 iOS / iPadOS 应用唯一统一分发源，可添加到 AltStore Classic、SideStore 或 Feather。各应用仓库原有的独立 AltStore / Feather 源已移除，统一由此仓库维护。

**订阅地址：**

```text
https://raw.githubusercontent.com/atsrxL/alt-repo/main/source.json
```

[一键添加到 AltStore](altstore://source?url=https%3A%2F%2Fraw.githubusercontent.com%2FatsrxL%2Falt-repo%2Fmain%2Fsource.json)

## 应用清单

| 应用 | 当前版本 | 最低系统 | 用途 | IPA 发布位置 |
| --- | --- | --- | --- | --- |
| Scatter | 0.9.15 | iOS 17 | 加密剪贴板与文件同步 | [scatter-altstore Releases](https://github.com/atsrxL/scatter-altstore/releases) |
| SendIt | 1.0.1 | iOS 16 | 分享上传到 SMB / WebDAV NAS | [sendit Releases](https://github.com/atsrxL/sendit/releases) |
| F50 Manager | 0.1.0 | iOS 17 | F50 蓝牙管理 | [F50Manager-iOS Releases](https://github.com/atsrxL/F50Manager-iOS/releases) |
| 映流 FlowStream | 0.9.2 | iOS 16 | SMB / WebDAV 视频播放器 | [FlowStream Releases](https://github.com/atsrxL/FlowStream/releases) |
| Pi VNC | 0.1.7 | iPadOS 18（仅 iPad） | 原生 PiKVM 远程控制 | 本仓库 [Releases](https://github.com/atsrxL/alt-repo/releases?q=pi-vnc) |

所有应用的元数据与图标统一维护在 `apps/<app>/app.json`，各应用的未签名 IPA 仍在对应仓库的 GitHub Releases 发布。

## 安装与版本

以上 IPA 需要使用自己的签名方式安装；此源适用于 AltStore Classic、SideStore 和 Feather，不是 AltStore PAL 公证源。F50 Manager 发布包为原有 0.1.0，不代表私有开发分支的后续更新。

## 更新流程

每次发布 iOS / iPadOS 新版 IPA 后，必须同步更新本仓库对应 `apps/<app>/app.json` 并重新生成 `source.json`（不要直接手工修改 `source.json`，否则会被重建脚本覆盖）：

```sh
python3 scripts/upsert_release.py \
  --app <app-slug> \
  --version <version> \
  --build <build-version> \
  --date <YYYY-MM-DD> \
  --url <https-ipa-url> \
  --size <bytes> \
  --notes "<更新说明>"
```

或修改 `apps/<app>/app.json` 后运行：

```sh
python3 scripts/sync.py
python3 scripts/sync.py --check
```

`apps/**` 推送到 `main` 后，GitHub Actions 也会自动校验并重建 `source.json`。最新版本以 [source.json](source.json) 为准。
