---
name: vibecoding-workflow
description: 完整的 vibecoding 工作流——读取需求 YAML，依次执行项目初始化、模板生成和规则校验（含自动修复循环）。当用户需要从需求文档一键生成完整项目时触发。触发关键词：执行需求、完整工作流、vibecoding workflow、从需求生成项目。
user-invocable: true
allowed-tools: Read, Write, Edit, Glob, Grep, Bash(python3*,mkdir*,ls*,wc*,test*)
---

# Vibecoding 完整工作流 Skill

从需求 YAML 文档一键执行：项目初始化 → 模板生成 → 规则校验（含自动修复）。

## 第一步：确认需求文档

向用户确认需求 YAML 文件路径（`requirementsPath`）。

如果用户没有现成的需求文件，引导用户按 [requirements-format.md](references/requirements-format.md) 格式提供。

## 第二步：读取并验证需求

读取需求 YAML 文件，验证以下字段：

| 字段 | 必填 | 说明 |
|------|------|------|
| `name` | 是 | 项目名称 |
| `package` | 是 | Java 包名 |
| `architecture` | 是 | 架构模式（lightweight-layered 或 full-ddd） |
| `team` | 否 | 团队标识 |
| `outputDir` | 否 | 输出目录 |
| `resources` | 是 | 资源列表 |

每个 resource 包含：

| 字段 | 必填 | 说明 |
|------|------|------|
| `name` | 是 | 资源名称 |
| `templates` | 否 | 要生成的模板列表（默认 ["rest-endpoint"]） |

如果验证失败，报告具体缺少或错误的字段，停止。

## 第三步：执行项目初始化

按照 `/project-init` Skill 的完整流程：

1. 确定 vibecoder 仓库根目录
2. 使用需求中的 `name`、`package`、`architecture`、`team`、`outputDir` 作为参数
3. 读取脚手架元数据和平台配置
4. 计算占位符替换表
5. 生成项目文件
6. 创建 `.gaia/vibecoding.yaml` 和 `.gaia/generated-manifest.json`

**如果初始化失败**：报告错误，停止。

## 第四步：执行模板生成

对需求中每个 `resources` 条目：

1. 如果 `templates` 包含 `rest-endpoint`（或未指定 templates），执行 `/generate-rest-endpoint` 流程
2. 如果 `templates` 包含 `dto-assembler`，执行 `/generate-dto-assembler` 流程

每个模板生成的完整流程：
- 读取项目配置
- 验证模板兼容性
- 计算占位符
- 生成文件
- 更新 manifest

**如果任何模板生成失败**：报告错误，停止。

## 第五步：执行规则校验

调用 harness 脚本执行规则校验和自动修复：

```bash
python3 {REPO_ROOT}/.codebuddy/skills/rule-check/scripts/harness.py \
  --repo-root {REPO_ROOT} \
  --project-path {projectPath} \
  --fix
```

解析 JSON 输出：
- `status`: "passed" 或 "failed"
- `violations`: 剩余违规列表
- `fixed`: 已修复的违规列表
- `iterations`: 修复迭代次数

**如果校验失败（2 轮后仍有违规）**：报告所有剩余违规，但不停止（项目已生成，用户可手动修复）。

## 第六步：报告总结

输出完整工作流结果：

```
=== Vibecoding 工作流完成 ===

项目路径: {projectPath}
架构模式: {architecture}
生成文件数: {totalCount}
  - 初始化: {initFileCount} 个文件
  - 模板生成: {genFileCount} 个文件

规则校验: {PASSED/FAILED}
  - 迭代次数: {iterations}
  - 已修复违规: {fixedCount}
  - 剩余违规: {remainingCount}
```

如果有剩余违规，逐条列出。

## 错误处理

- 任何步骤失败时，报告具体错误信息
- 初始化失败 → 停止，不继续生成
- 生成失败 → 停止，不继续校验
- 校验失败 → 不停止，但标记为需要手动修复
