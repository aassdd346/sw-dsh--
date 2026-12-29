# sw-rough-modeling

[English](README.en.md) | 中文

**DeepSeek Harness（DSH）Skill：用自然语言在正在运行的 SOLIDWORKS 里快速做“大概能用”的机械粗模型。**

它擅长把一个没有完整尺寸的机械需求，先变成参数表，再按工程常识补全默认值，在 SOLIDWORKS 里建模并做独立校验，最后把“生成了什么、用了哪些假设、哪里需要确认”写清楚。它面向粗模型和概念装配，不替代精确设计、公差链分析或工程图出图。

## 特性

- 只引用经过探测的真实 `sw_*` 工具，不虚构孔、阵列、倒角或材质工具。
- 前置调用 `sw_status`；SOLIDWORKS 未运行时不冷启动，直接提示用户手动打开。
- 缺失非关键尺寸时先补全默认值，给出“假设参数”和“待确认项”。
- 每个主要特征完成后，用 `pwsh` 把 SOLIDWORKS 置前并等待约 0.5 s。
- 保存前独立校验包围盒（关键尺寸偏差 ≤ 1 mm）、重建状态、体积/质量和实体数。
- 文件名统一使用 `DSH_<描述名>.sldprt` / `.sldasm`，不覆盖已有用户文件。
- 只有用户明确说“出图/工程图”时才调用 `sw_drawing`。

## 已验证环境

- DSH `0.4.0-rc.2`
- Windows + SOLIDWORKS 2020 SP0（上游桥接声明支持 2016+，本仓库实测于 2020 SP0）
- [`@dshworks/dsh-solidworks@0.2.3`](https://www.npmjs.com/package/@dshworks/dsh-solidworks)，MIT 许可；**不在本仓库内分发，需要单独安装**
- DSH 所在环境提供 PowerShell `pwsh`，用于置前窗口和保存前检查目标路径

## 安装与使用

1. 在当前 DSH profile 中安装并启用 `@dshworks/dsh-solidworks@0.2.3`（可通过 DSH 的 Plugins / 插件管理器安装 Bundle；如果你的 DSH 版本需要重启，则重启一次）。
2. **手动启动 SOLIDWORKS** 并保持运行；Skill 自身不会启动 SOLIDWORKS。
3. 把这个仓库文件夹放到 `<你的项目>/.agents/skills/sw-rough-modeling/`，让 `SKILL.md` 位于该文件夹根部。在项目根执行：

   ```powershell
   git clone <仓库 URL> .agents/skills/sw-rough-modeling
   ```

   也可以把整个文件夹复制到 `%USERPROFILE%\.agents\skills\sw-rough-modeling`，作为用户级 Skill。
4. 在项目根启动 DSH 新会话。直接用自然语言描述需求即可触发；也可显式调用：

   ```text
   /sw-rough-modeling 帮我建一个大概 120×80×8 的法兰，中心 φ40 通孔，四角 4 个 M8 通孔，材料普通碳钢，先不用出图。
   ```

默认情况下桥接把新文件写入它的输出目录（通常是 `%USERPROFILE%\Documents\dsh-solidworks`），并拒绝覆盖已有源文件。Skill 会在保存前检查目标文件名是否存在。

`@dshworks/dsh-solidworks@0.2.3` 的 `sw_edit` 没有 `material` 参数，Skill 已注明这一限制，不会编造材质操作。仓库示例通过额外的本机 SolidWorks COM 接口赋材质并用 `sw_inspect` 回读确认；示例中的质量数值按实际材质“普通碳钢”（7800 kg/m³）计算。

## 示例

| 示例 | 预览 | 内容 |
| --- | --- | --- |
| [壳体蜗轮蜗杆装配](examples/worm-gear-assembly/README.md) | ![蜗轮蜗杆装配预览](examples/worm-gear-assembly/preview.png) | 开顶壳体、30 齿简化蜗轮、带环槽的阶梯蜗杆和三零件装配 |
| [安装板](examples/mounting-plate/README.md) | ![安装板预览](examples/mounting-plate/preview.png) | 80×60×10 安装板，4×φ6.6 通孔，中心 φ20 通孔 |

蜗轮蜗杆装配是**概念模型**：蜗杆用环形槽近似螺纹外观，蜗轮使用离散多边形齿形，三个零件固定定位且没有运动配合。不要把它用于制造、运动仿真或强度校核。

## 仓库结构

```text
.
├── SKILL.md
├── README.md / README.en.md
├── LICENSE
├── examples/
│   ├── mounting-plate/
│   └── worm-gear-assembly/
├── scripts/validate_repo.py
└── .github/workflows/validate.yml
```

## 本地与 CI 校验

本地运行无第三方依赖的检查：

```powershell
python scripts/validate_repo.py
```

GitHub Actions 会在 push 和 pull request 时运行同一检查，验证 Skill 的精确名称、触发 description、必需章节、真实工具名以及示例资产是否存在。CI 不运行 SOLIDWORKS；CAD 校验是在本机完成的，详细数值记录在示例 README 中。

需要本地发布压缩包时运行：

```powershell
python scripts/package_release.py
```

该脚本在 `dist/` 中生成完整仓库 ZIP、仅含 `SKILL.md` 的安装包 ZIP，以及 `SHA256SUMS.txt`。

## 许可与致谢

本 Skill 依赖的 SOLIDWORKS 桥接是 [`@dshworks/dsh-solidworks`](https://github.com/dshworks/dsh-solidworks)（MIT，Copyright (c) 2026 dshworks），本仓库不包含它。仓库中的 Skill 与示例内容采用 [MIT License](LICENSE)。
