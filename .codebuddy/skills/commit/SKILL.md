---
name: commit
description: 提交代码并自动触发治理规则校验。校验失败时 AI 自动修复，最多重试 2 次，仍失败则让用户介入。触发关键词：提交、commit、提交代码、git commit。
user-invocable: true
allowed-tools: Read, Write, Edit, Glob, Grep, Bash(git*), Bash(python3*)
---

# 代码提交 Skill

封装 git add + commit 流程，自动触发治理规则校验。校验失败时 AI 修复代码并重试，最多 2 次。

## 第一步：执行 git add

```bash
git add -A
```

## 第二步：执行 git commit

```bash
git commit -m "{用户提供的提交信息}"
```

## 第三步：判断提交结果

### 如果提交成功（exit 0）

输出提交成功信息，流程结束。

### 如果提交失败（exit 1）— pre-commit hook 拦截

1. 从 hook 输出中检测 `GAIA_VIOLATIONS_DETECTED=true`
2. 提取 `GAIA_VIOLATIONS_JSON` 和 `END_OF_JSON` 之间的 JSON 内容
3. 解析 JSON，提取 `violations` 列表
4. 进入第四步（AI 修复流程）

如果提交失败但**不是** hook 拦截（没有 `GAIA_VIOLATIONS_DETECTED`），直接报错退出。

## 第四步：AI 修复流程（最多重试 2 次）

设置重试计数器 `attempt = 0`，最大重试次数 `max_attempts = 2`。

### 循环

1. **分析违规**：从 violations 列表中逐条分析违规内容

2. **AI 修复**：根据违规类型修复代码

   | 违规类型 | 修复方式 |
   |---------|---------|
   | forbidden-text-marker | 删除含 TODO/FIXME 的行 |
   | forbidden-dependency-marker | 从 pom.xml 移除违禁 dependency 块 |
   | layer-dependency | 删除违规 import 行，必要时调整代码 |
   | naming-convention | 重命名类和文件，更新所有引用 |
   | tests-required | 创建测试文件 |
   | required-path | 创建缺失的目录或文件 |
   | helper-sprawl | 合并或删除多余的 Util/Helper/Manager 类 |
   | large-file | 与用户讨论拆分方案 |
   | long-method | 与用户讨论重构方案 |
   | managed-zones | 与用户讨论文件迁移方案 |

3. **重新暂存并提交**：
   ```bash
   git add -A
   git commit -m "{原提交信息}"
   ```

4. **判断结果**：
   - 如果提交成功 → 输出修复内容，流程结束
   - 如果提交失败且仍有 `GAIA_VIOLATIONS_DETECTED` → `attempt += 1`
     - 如果 `attempt <= max_attempts` → 继续循环
     - 如果 `attempt > max_attempts` → **进入第五步（用户介入）**

## 第五步：用户介入

输出以下信息：

```
提交失败 — AI 修复 2 次后仍有违规未解决

剩余违规：
| 规则 | 严重度 | 消息 |
|------|--------|------|

请手动修复以上违规后重新提交。
```

等待用户指示后继续。

## 重要约束

- **不要使用 harness.py --fix**，所有修复由 AI 通过 Edit/Write 工具完成
- pre-commit hook 只负责检查和报告，不做任何自动修复
- 修复时只修改违规相关的代码，不要做无关的重构
- 每次修复后必须重新 `git add -A` 确保修复的文件被暂存
- large-file 和 long-method 类违规不自动修复，直接让用户介入
