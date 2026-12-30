<div align="center">

# Palladium

tame.gg 面向高负载 Paper 服务器的 Minecraft 服务端分支。

[![Build](https://img.shields.io/github/actions/workflow/status/tame-gg/palladium/build.yml?style=for-the-badge&label=build)](https://github.com/tame-gg/palladium/actions/workflows/build.yml)
[![Release](https://img.shields.io/github/actions/workflow/status/tame-gg/palladium/release.yml?style=for-the-badge&label=release)](https://github.com/tame-gg/palladium/releases)

[English](../../README.md) | **中文**

</div>

Palladium 基于 [Leaf](https://github.com/Winds-Studio/Leaf)、[Purpur](https://github.com/PurpurMC/Purpur) 和 [Paper](https://papermc.io/)，保留上游性能优化与插件接口，并提供 Palladium 自己的性能观测、运行安全、测试和发布工具。

> [!WARNING]
> 切换服务端前，请备份世界和配置，在测试环境验证插件，并对实验性异步功能进行实际负载测试。

## 功能

- Paper 风格的管理和插件接口。
- 异步寻路、区块发送、玩家数据保存、生物生成和实体追踪方面的优化。
- 通过 `/palladium perf` 查看队列、异步任务及 JVM 内存信息。
- 为高风险优化保留监控、回退和分阶段部署方案。

## 下载和构建

查看 [Palladium 发布页](https://github.com/tame-gg/palladium/releases) 或 [构建工作流](https://github.com/tame-gg/palladium/actions/workflows/release.yml)。

需要 Java 21，当前目标为 Minecraft 1.21.11。

```bash
git clone https://github.com/tame-gg/palladium.git
cd palladium
./gradlew applyAllPatches
./gradlew check
./gradlew createMojmapPaperclipJar
scripts/prepareRelease.sh dist
```

使用 `scripts/verifyLocal.sh` 执行本地验证。

## API

Palladium 分发使用 `gg.tame.palladium:leaf-api:1.21.11-R0.1-SNAPSHOT`。为兼容现有构建，保留继承的模块名称；Palladium 自有 Java 包为 `gg.tame.palladium`。详见 [英文 README](../../README.md) 的 API 部分。

## 许可证和致谢

Palladium 保留上游补丁的作者署名和许可条件。感谢 Paper、Purpur、Leaf、Gale、Pufferfish、Leaves 及其他贡献项目。详见 [LICENSE.md](../../LICENSE.md)、[许可证目录](../../licenses) 和每个补丁页眉。
