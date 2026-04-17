# 检查-修复-重新检查 循环协议

## 概述

执行所有规则检查后，如果发现违规，AI 尝试自动修复可修复的违规项，然后重新检查。此循环最多运行 2 轮迭代。

## 协议流程

### 初始检查（迭代 0）

1. 执行所有规则 handler 对项目进行检查
2. 收集所有违规项
3. 如果无违规：
   - 报告："PASSED - 所有规则检查通过"
   - 结束
4. 如果有违规：
   - 报告所有违规
   - 对每个违规分类为 **可自动修复** 或 **不可修复**（见下方决策表）
   - 如果没有任何可修复的违规：报告 FAILED，列出违规，结束
   - 对可修复的违规执行修复
   - 进入迭代 1

### 迭代 1

1. 重新执行**所有**规则 handler（不仅之前失败的，因为修复可能引入新问题）
2. 如果无违规：
   - 报告："PASSED - 自动修复后所有规则检查通过（第 1 轮）"
   - 结束
3. 如果有新违规或残留违规：
   - 报告剩余违规
   - 尝试修复本轮新增的可修复项
   - 进入迭代 2

### 迭代 2（最终）

1. 重新执行所有规则 handler
2. 报告最终状态：
   - 如果无违规："PASSED - 自动修复后所有规则检查通过（第 2 轮）"
   - 如果有违规："FAILED - 经过 2 轮自动修复后仍有 {N} 个违规项"
3. 列出所有剩余违规
4. **不再尝试修复**

## 自动修复决策表

| 违规 | 可自动修复？ | 修复步骤 |
|------|:-:|----------|
| 缺少目录（required_path） | 是 | `mkdir -p {projectPath}/{path}` |
| 缺少 pom.xml（required_path） | 否 | 无法生成有意义的 pom.xml |
| 缺少 .gaia/vibecoding.yaml（required_path） | 否 | 项目未初始化，用户必须先执行 /project-init |
| 缺少 .gaia/generated-manifest.json（required_path） | 是 | 创建 `{"entries": []}` |
| 源码中的 TODO/FIXME（forbidden_markers） | 是 | 读取文件，删除包含 TODO/FIXME 的注释行，写回 |
| 禁止的 pom 依赖（forbidden_markers） | 是 | 读取 pom.xml，移除对应的 `<dependency>...</dependency>` 块，写回 |
| 无测试文件（tests_required） | 部分 | 在 `src/test/java/{PACKAGE_PATH}/` 下创建 stub 测试类（如 `SmokeTest.java`） |
| 分层依赖违规（layer_dependency） | 是 | 读取文件，移除违规 import 行，添加注释说明应通过 Service 层调用 |
| 命名规范违规（naming_convention） | 是 | 重命名类和文件，用 Grep 查找并更新所有 import 引用 |
| 大文件（large_file） | 否 | 需设计决策拆分方案 |
| 超长方法（long_method） | 否 | 需设计决策重构方案 |
| Helper 泛滥（helper_sprawl） | 否 | 需设计决策合并方案 |
| 文件在受控目录外（managed_zones） | 否 | 结构性问题，需设计决策 |

## 重要规则

- 只修复 **error** 严重度的违规；**warning** 仅为建议，不触发修复
- 如果没有任何违规可自动修复，**不要进入迭代** — 直接报告 FAILED
- 每轮修复后必须重新执行**全部**规则检查（修复可能引入新问题）
- 到达 2 轮上限后**必须停止**，即使仍有可修复项
- 不要修改非 vibecoder 生成的文件，除非用户明确授权
