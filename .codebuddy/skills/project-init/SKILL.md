---
name: project-init
description: 从标准脚手架初始化 Java/Spring Boot 项目。当用户需要创建新的 Java 服务工程时触发。触发关键词：初始化项目、新建项目、init project、创建服务。
user-invocable: true
allowed-tools: Read, Write, Edit, Glob, Grep, Bash(mkdir*,ls*)
---

# 项目初始化 Skill

从标准脚手架创建 Java/Spring Boot 工程，包含基线依赖、分层目录、gaia 配置和生成清单。

## 第一步：确定 vibecoder 仓库根目录

从当前工作目录向上查找包含 `configs/platform/default.yaml` 的目录，即为仓库根目录（`REPO_ROOT`）。

如果找不到，向用户确认仓库根目录路径。

## 第二步：收集参数

向用户确认以下参数：

| 参数 | 必填 | 说明 | 示例 |
|------|------|------|------|
| projectName | 是 | 项目名称 | `order-service` |
| packageName | 是 | Java 包名 | `com.gaia.order` |
| architectureMode | 否 | 架构模式，默认 `lightweight-layered` | `lightweight-layered` 或 `full-ddd` |
| team | 否 | 团队标识，默认 `platform` | `platform` |
| outputDir | 否 | 输出目录，默认 `{REPO_ROOT}/out/{projectName}` | `/tmp/my-project` |

## 第三步：校验参数

- `architectureMode` 必须是 `lightweight-layered` 或 `full-ddd`
- `packageName` 必须是合法 Java 包名（小写字母、数字、点分隔）
- `projectName` 不能为空
- 输出目录不能已存在，如果已存在则报错停止

## 第四步：读取脚手架元数据

读取 `{REPO_ROOT}/scaffolds/java/{architectureMode}/scaffold.yaml`，获取：

- `version`：脚手架版本号
- `baseDependencies`：基线依赖列表（groupId, artifactId）
- `layers`：分层目录定义

## 第五步：读取平台配置

读取 `{REPO_ROOT}/configs/platform/default.yaml`，获取：

- `javaVersion`：Java 版本（默认 21）
- `springBootVersion`：Spring Boot 版本（默认 4.0.3）
- `qualityGates`：质量门禁规则
- `managedZones`：受控目录
- `redLineRules`：红线规则
- `dependencyBundles.base`：基础依赖（当脚手架未定义 baseDependencies 时使用）

如果指定了 `team`，再读取 `{REPO_ROOT}/configs/teams/{team}.yaml`，将团队配置深度合并覆盖平台配置。

## 第六步：计算占位符替换表

按照 [scaffold-placeholders.md](references/scaffold-placeholders.md) 中的规则计算替换表：

| 占位符 | 计算方式 | 示例 |
|--------|----------|------|
| `__PROJECT_NAME__` | projectName 原值 | `order-service` |
| `__PROJECT_NAME_PASCAL__` | 按非字母数字拆分，每段首字母大写 | `OrderService` |
| `__PACKAGE_NAME__` | packageName 原值 | `com.gaia.order` |
| `__PACKAGE_PATH__` | packageName 中 `.` 替换为 `/` | `com/gaia/order` |
| `__ARCHITECTURE_MODE__` | architectureMode 原值 | `lightweight-layered` |
| `__JAVA_VERSION__` | 配置中的 javaVersion | `21` |
| `__SPRING_BOOT_VERSION__` | 配置中的 springBootVersion | `4.0.3` |
| `__SCAFFOLD_VERSION__` | scaffold.yaml 中的 version | `0.1.0` |
| `__BASE_DEPENDENCIES__` | 每个依赖渲染为 Maven dependency 块 | 见下方 |

`__BASE_DEPENDENCIES__` 渲染规则：每个依赖生成：

```xml
        <dependency>
            <groupId>{groupId}</groupId>
            <artifactId>{artifactId}</artifactId>
        </dependency>
```

## 第七步：生成项目文件

1. 使用 Glob 列出 `{REPO_ROOT}/scaffolds/java/{architectureMode}/files/` 下所有文件
2. 对每个文件：
   a. Read 读取模板内容
   b. 将所有 `__PLACEHOLDER__` 替换为对应的计算值（同时替换文件内容中的占位符和文件路径中的占位符）
   c. Write 写入到 `{outputDir}/{替换后的相对路径}`
3. 记录所有生成的文件路径列表

## 第八步：创建 .gaia 配置

在输出目录下创建 `.gaia/vibecoding.yaml`：

```yaml
projectName: {projectName}
packageName: {packageName}
architectureMode: {architectureMode}
scaffoldVersion: {scaffoldVersion}
team: {team}
qualityGates: {from merged config}
openapiPolicy: {from merged config}
managedZones: {from merged config}
```

## 第九步：创建生成清单

在输出目录下创建 `.gaia/generated-manifest.json`：

```json
{
  "entries": [
    {
      "action": "project-init",
      "source": "scaffolds/java/{architectureMode}",
      "files": ["{所有生成的文件路径}"],
      "timestamp": "{当前时间 ISO 格式}",
      "metadata": {
        "projectName": "{projectName}",
        "packageName": "{packageName}",
        "architectureMode": "{architectureMode}",
        "scaffoldVersion": "{scaffoldVersion}"
      }
    }
  ]
}
```

## 第十步：报告结果

输出：
- 项目根目录路径
- 生成的文件数量
- 架构模式
- Git hooks 安装状态（pre-commit, commit-msg）
- 提示：使用 `/commit` 提交代码，会自动触发规则检查；检查失败时 AI 自动修复，最多重试 2 次，仍失败则让用户介入

## 第十一步：初始化 Git 仓库并安装 hooks

1. 在输出目录执行 `git init`
2. 执行 `vibecoder hooks-install --project-path {outputDir}`
3. 确认 hooks 安装成功（pre-commit, commit-msg）

此步骤确保项目在 git commit 时自动触发规则检查，检查失败时 AI 会自动修复代码（最多重试 2 次，仍失败则让用户介入）。建议使用 `/commit` 命令提交代码。
