---
name: commit
description: 提交代码并自动触发治理规则校验。error 级违规阻止提交并 AI 自动修复（最多 2 次），warning 级仅报告不阻止，仍失败则让用户介入。触发关键词：提交、commit、提交代码、git commit。
user-invocable: true
allowed-tools: Read, Write, Edit, Glob, Grep, Bash(git*), Bash(python3*)
---

# 代码提交 Skill

封装 git add + commit 流程，自动触发治理规则校验。基于三级治理模型处理违规。

## 三级治理模型

| 级别 | 严重度 | 提交行为 | AI 修复 |
|------|--------|---------|---------|
| 红线 | error  | 阻止提交 | 自动修复 |
| 警告 | warning | 不阻止，仅报告 | 不修复 |
| 建议 | info   | 不参与 hook | 仅 /rule-check |

对标行业规范：阿里巴巴 Java 开发手册 / SonarQube / OWASP / FindSecBugs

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

检查 hook 输出中是否有 `GAIA_WARNINGS_DETECTED=true`：
- 如果有警告，解析 `GAIA_WARNINGS_JSON`，输出警告报告但不阻止提交
- 输出提交成功信息，流程结束

### 如果提交失败（exit 1）— pre-commit hook 拦截

1. 从 hook 输出中检测 `GAIA_VIOLATIONS_DETECTED=true`
2. 提取 `GAIA_VIOLATIONS_JSON` 和 `END_OF_JSON` 之间的 JSON 内容
3. 解析 JSON，提取 `violations` 列表
4. 按 severity 分组：
   - **error** 级违规 → 进入第四步（AI 修复流程）
   - **warning** 级违规 → 仅记录，不触发 AI 修复
5. 进入第四步（AI 修复流程）

如果提交失败但**不是** hook 拦截（没有 `GAIA_VIOLATIONS_DETECTED`），直接报错退出。

## 第四步：AI 修复流程（最多重试 2 次）

**仅修复 error 级违规**。warning 级违规仅报告，不触发 AI 修复。

设置重试计数器 `attempt = 0`，最大重试次数 `max_attempts = 2`。

### 循环

1. **分析违规**：从 violations 列表中筛选 `severity == "error"` 的违规，逐条分析

2. **AI 修复**：根据违规类型修复代码

   | 违规类型 | 修复方式 |
   |---------|---------|
   | forbidden-text-marker | 删除含 TODO/FIXME 的行 |
   | forbidden-dependency-marker | 从 pom.xml 移除违禁 dependency 块 |
   | layer-dependency | 删除违规 import 行，必要时调整代码 |
   | forbidden-import | 删除违规 import 行，调整代码 |
   | forbidden-text | 删除违规文本或注释 |
   | no-empty-catch | 在空 catch 块中添加日志记录 |
   | no-hardcoded-credentials | 将硬编码凭证提取为配置变量 |
   | no-sql-concat | 将 SQL 拼接改为参数化查询 |
   | require-input-validation | 在 @RequestBody 参数上添加 @Valid/@Validated |
   | naming-convention | 重命名类和文件，更新所有引用 |
   | tests-required | 创建测试文件 |
   | manifest-required | 创建缺失的 manifest 文件 |
   | required-path | 创建缺失的目录或文件 |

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

### 以下违规不自动修复，直接让用户介入

| 违规类型 | 原因 |
   |---------|------|
   | large-file-detection | 需要用户确认拆分方案 |
   | long-method-detection | 需要用户确认重构方案 |
   | helper-sprawl | 需要用户确认合并方案 |
   | managed-zones | 需要用户确认迁移方案 |
   | max-parameters | 需要用户确认方法签名变更 |
   | boolean-naming | warning 级，不触发 AI 修复 |

## 第五步：用户介入

输出以下信息：

```
提交失败 — AI 修复 2 次后仍有违规未解决

剩余 error 级违规：
| 规则 | 消息 |
|------|------|

本次 warning 级提醒（不阻止提交）：
| 规则 | 消息 |
|------|------|

请手动修复以上 error 级违规后重新提交。warning 级可择时优化。
```

等待用户指示后继续。

## 重要约束

- **不要使用 harness.py --fix**，所有修复由 AI 通过 Edit/Write 工具完成
- pre-commit hook 只负责检查和报告，不做任何自动修复
- **仅修复 error 级违规**，warning 级仅报告，info 级不参与 hook
- 修复时只修改违规相关的代码，不要做无关的重构
- 每次修复后必须重新 `git add -A` 确保修复的文件被暂存
- large-file、long-method、helper-sprawl、max-parameters 类违规不自动修复，直接让用户介入
