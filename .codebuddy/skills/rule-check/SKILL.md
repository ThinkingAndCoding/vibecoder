---
name: rule-check
description: 对 gaia 管理项目执行全部治理规则校验。如果发现违规，自动修复并重新校验，最多 2 轮。当用户需要检查代码规范、运行质量门禁、校验架构合规时触发。触发关键词：检查代码、校验规则、rule check、质量检查、合规检查。
user-invocable: true
allowed-tools: Read, Write, Edit, Glob, Grep, Bash(python3*,wc*,ls*,mkdir*,test*)
---

# 规则校验 Skill

对 gaia 管理项目执行全部治理规则校验。通过调用独立 harness 脚本完成确定性检查，AI 负责解析结果和处理无法自动修复的违规。

## 第一步：确定 vibecoder 仓库根目录

从当前工作目录向上查找包含 `configs/platform/default.yaml` 的目录，即为 `REPO_ROOT`。

## 第二步：确认项目路径

向用户确认目标项目路径（`projectPath`），该路径下必须存在 `.gaia/vibecoding.yaml`。

如果不存在，报错："项目未初始化，请先执行 /project-init"。

## 第三步：调用 harness 脚本执行检查 + 自动修复

执行以下命令（带 `--fix` 自动修复）：

```bash
python3 {REPO_ROOT}/.codebuddy/skills/rule-check/scripts/harness.py \
  --repo-root {REPO_ROOT} \
  --project-path {projectPath} \
  --fix
```

如需指定 team 覆盖配置，添加 `--team {teamName}` 参数。

如只检查不修复，去掉 `--fix` 参数。

## 第四步：解析 harness 输出

harness 输出 JSON，结构如下：

```json
{
  "status": "passed" | "failed",
  "violations": [
    {
      "rule": "required-path",
      "ruleId": "required-path",
      "severity": "error",
      "message": "Missing required path: pom.xml"
    }
  ],
  "fixed": [
    {
      "rule": "forbidden-text-marker",
      "ruleId": "no-forbidden-markers",
      "severity": "error",
      "message": "Forbidden marker 'TODO' found in Foo.java"
    }
  ],
  "iterations": 2
}
```

## 第五步：向用户报告结果

### 如果 status 为 "passed"

```
PASSED - 所有规则检查通过 {projectPath}
```

如果 `fixed` 列表非空，额外说明："自动修复了 N 个违规项（经过 M 轮迭代）"。

### 如果 status 为 "failed"

```
FAILED - {N} 个违规项（经过 {M} 轮自动修复）
```

违规列表表格：

| 规则 | 严重度 | 消息 | 可修复 |
|------|--------|------|--------|
| required-path | error | Missing required path: pom.xml | 否 |

**可修复判断**：以下违规类型 harness 无法自动修复，需 AI 或人工处理：

| 违规类型 | 原因 |
|----------|------|
| 缺少 pom.xml | 无法自动生成有意义的 pom.xml |
| 缺少 .gaia/vibecoding.yaml | 项目未初始化 |
| managed-zones | 结构性问题，需设计决策 |
| large-file | 需设计决策拆分方案 |
| long-method | 需设计决策重构方案 |
| helper-sprawl | 需设计决策合并方案 |
| naming-convention | 涉及重命名类/文件及所有引用，需 AI 处理 |

## 第六步：处理无法自动修复的违规（可选）

如果用户要求修复剩余违规，根据违规类型逐一处理：

- **naming-convention**：使用 Edit/Grep 工具重命名类和文件，更新所有引用
- **large-file / long-method**：与用户讨论拆分/重构方案后执行
- **缺少 pom.xml**：建议用户执行 /project-init 初始化项目
- **managed-zones**：与用户讨论文件迁移方案

修复完成后，**再次调用 harness 脚本**（不带 `--fix`）验证修复效果。

## harness 脚本说明

脚本位置：`.codebuddy/skills/rule-check/scripts/harness.py`

独立 Python 脚本，不依赖 vibecoder 包，直接内嵌全部 10 个规则 handler：

| Handler | 检查内容 |
|---------|----------|
| required_path | 必需路径是否存在 |
| managed_zones | 生成文件是否在受控目录内 |
| forbidden_markers | TODO/FIXME 标记、禁止的 pom 依赖 |
| tests_required | 是否存在 Java 测试 |
| layer_dependency | 分层依赖违规（如 Controller 引用 Repository） |
| naming_convention | 类命名规范（如 Controller 后缀） |
| large_file | 文件行数超限（默认 500 行） |
| long_method | 方法行数超限（默认 80 行） |
| helper_sprawl | Util/Helper/Manager 类过多（默认 3 个） |
| process_check | no-op，由 hooks/CI 执行 |

自动修复能力：
- 创建缺失目录和 manifest 文件
- 删除 TODO/FIXME 行
- 移除禁止的 pom 依赖块
- 移除违规 import 行
- 创建 stub 测试类

退出码：0=通过，1=有违规，2=参数错误

## 重要约束

- 只修复 `error` 严重度的违规，`warning` 仅为建议
- harness 脚本最多 2 轮修复迭代，到达上限后停止
- 不要修改非 vibecoder 生成的文件（除非用户明确授权）
- process_check handler 是 no-op，由 hooks/CI 执行
