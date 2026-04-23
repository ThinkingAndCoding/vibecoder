# vibecoder

AI 协同研发治理平台 — 通过 CodeBuddy Skills 生成符合规范的 Java/Spring Boot 项目，并自动校验和修复违规。

## 核心能力

- **Skills**: 6 个 CodeBuddy Skills，AI 交互时自动触发，生成规范代码
- **Harness**: 独立 Python 脚本，确定性执行 18 项规则检查，支持自动修复
- **三级治理**: 红线（error）阻止提交 + AI 修复 / 警告（warning）仅报告 / 建议（info）手动检查
- **行业规范对标**: 阿里巴巴 Java 开发手册 / SonarQube / OWASP / FindSecBugs
- **Assets**: 脚手架、模板、规则、配置等标准资产，YAML 驱动
- **Git Hooks**: 项目初始化时自动安装 pre-commit / commit-msg hooks，提交即校验
- **AI 修复**: 提交时 error 级违规不通过，AI 自动修复代码，最多重试 2 次，仍失败则让用户介入

## 快速开始

### 方式一：CodeBuddy Skills（推荐）

将本项目 clone 到本地，在 CodeBuddy Code 中打开，Skills 会自动加载。在对话中输入：

```
/project-init
```

按提示输入项目名、包名等参数，AI 会自动生成完整项目（含 git init 和 hooks 安装）。然后继续：

```
/generate-rest-endpoint
/generate-dto-assembler
/commit
```

提交代码时使用 `/commit`，会自动触发规则检查；error 级违规 AI 自动修复，warning 级仅报告不阻止提交。

也可以单独运行规则检查：

```
/rule-check
```

### 方式二：CLI 命令

```bash
# 安装依赖
pip install rich pyyaml

# 初始化 Java/Spring Boot 工程
PYTHONPATH=src python3 -m vibecoder.cli init \
  --project-name demo-order \
  --package-name com.example.order

# 生成 REST 端点
PYTHONPATH=src python3 -m vibecoder.cli generate \
  --project-path ./demo-order \
  --template-name rest-endpoint \
  --resource-name Order

# 生成 DTO/Assembler
PYTHONPATH=src python3 -m vibecoder.cli generate \
  --project-path ./demo-order \
  --template-name dto-assembler \
  --resource-name Order

# 执行规则检查
PYTHONPATH=src python3 -m vibecoder.cli check \
  --project-path ./demo-order

# 安装 Git Hooks
PYTHONPATH=src python3 -m vibecoder.cli hooks-install \
  --project-path ./demo-order
```

### 方式三：Harness 脚本（独立校验）

```bash
# 只检查不修复
python3 .codebuddy/skills/rule-check/scripts/harness.py \
  --repo-root /path/to/vibecoder \
  --project-path /path/to/your-project

# 检查并自动修复（最多 2 轮）
python3 .codebuddy/skills/rule-check/scripts/harness.py \
  --repo-root /path/to/vibecoder \
  --project-path /path/to/your-project \
  --fix

# 指定 team 配置
python3 .codebuddy/skills/rule-check/scripts/harness.py \
  --repo-root /path/to/vibecoder \
  --project-path /path/to/your-project \
  --team your-team \
  --fix
```

## 完整示例

以创建 `demo-order` 项目为例：

```bash
# 1. 初始化项目（lightweight-layered 架构）
PYTHONPATH=src python3 -m vibecoder.cli init \
  --project-name demo-order \
  --package-name com.example.order \
  --architecture-mode lightweight-layered \
  --output-dir /tmp/demo

# 生成文件：
#   pom.xml
#   src/main/java/com/example/order/DemoOrderApplication.java
#   src/main/java/com/example/order/interfaces/rest/HealthController.java
#   src/main/java/com/example/order/application/service/HealthApplicationService.java
#   src/main/java/com/example/order/interfaces/rest/dto/HealthResponse.java
#   src/main/java/com/example/order/interfaces/rest/assembler/HealthAssembler.java
#   src/main/resources/application.yaml
#   src/test/java/com/example/order/ApplicationTests.java
#   .gaia/vibecoding.yaml
#   .gaia/generated-manifest.json

# 2. 生成 Order 资源的 REST 端点
PYTHONPATH=src python3 -m vibecoder.cli generate \
  --project-path /tmp/demo/demo-order \
  --template-name rest-endpoint \
  --resource-name Order

# 3. 生成 Order 资源的 DTO/Assembler
PYTHONPATH=src python3 -m vibecoder.cli generate \
  --project-path /tmp/demo/demo-order \
  --template-name dto-assembler \
  --resource-name Order

# 4. 运行规则检查
python3 .codebuddy/skills/rule-check/scripts/harness.py \
  --repo-root . \
  --project-path /tmp/demo/demo-order
```

## 6 个 Skills 说明

| Skill | 触发方式 | 功能 |
|-------|---------|------|
| `project-init` | `/project-init` | 从脚手架初始化 Java/Spring Boot 项目（自动 git init + hooks 安装） |
| `generate-rest-endpoint` | `/generate-rest-endpoint` | 生成 Controller + ApplicationService + Test |
| `generate-dto-assembler` | `/generate-dto-assembler` | 生成 Request/Response DTO + Assembler + Test |
| `commit` | `/commit` | 提交代码，自动触发规则校验，error 级 AI 修复（最多 2 次） |
| `rule-check` | `/rule-check` | 执行全部规则校验，自动修复违规（最多 2 轮） |
| `vibecoding-workflow` | `/vibecoding-workflow` | 从需求 YAML 一键完成初始化→生成→校验 |

## 三级治理模型

基于阿里巴巴 Java 开发手册、SonarQube、OWASP、FindSecBugs 行业规范，所有规则分为三级：

| 级别 | 严重度 | 提交行为 | AI 修复 | 规则数 |
|------|--------|---------|---------|--------|
| 红线 | error  | 阻止提交 | 自动修复 | ~15 |
| 警告 | warning | 不阻止，仅报告 | 不修复 | ~10 |
| 建议 | info   | 不参与 hook | 仅 /rule-check | 按需 |

### 18 项规则检查

#### 架构类（rules/architecture/java.yaml）

| 规则 Handler | 严重度 | 检查内容 | 行业对标 |
|-------------|--------|----------|---------|
| `layer_dependency` | error | 分层依赖违规（Controller→Repository、Domain→Infrastructure） | Clean Architecture, 阿里手册分层规约 |
| `forbidden_import` | error | Service 层禁止 import REST 注解、DTO 禁止 import Domain | 阿里手册分层规约 |
| `forbidden_text` | error | 禁止 TODO/FIXME 标记 | 阿里手册注释规约 |
| `controller_no_service_direct` | warning | Controller 直接调用 Repository（应通过 Service） | Clean Architecture |
| `required_path` | error | 必需路径（pom.xml, .gaia/vibecoding.yaml, src/main/java, src/test/java） | — |
| `managed_zones` | error | 生成文件是否在受控目录内 | — |

#### 质量类（rules/quality/java.yaml）

| 规则 Handler | 严重度 | 检查内容 | 行业对标 |
|-------------|--------|----------|---------|
| `forbidden_markers` | error | 禁止 TODO/FIXME 标记 | 阿里手册注释规约 |
| `tests_required` | error | 是否存在 Java 测试 | — |
| `manifest_required` | error | 是否存在 .gaia/generated-manifest.json | — |
| `no_system_out` | error | 禁止 System.out.println（应使用 Logger） | 阿里手册日志规约 |
| `no_empty_catch` | error | 禁止空 catch 块 | SonarQube S1166 |
| `no_hardcoded_credentials` | error | 禁止硬编码凭证 | SonarQube S2068 |
| `naming_convention` | warning | 类命名规范（Controller/ApplicationService/Repository 后缀） | 阿里手册命名规约 |
| `large_file` | warning | 文件行数超限（默认 500 行） | SonarQube S104 |
| `long_method` | warning | 方法行数超限（默认 80 行） | SonarQube S138 |
| `helper_sprawl` | warning | Util/Helper/Manager 类过多（默认 3 个） | — |
| `max_parameters` | warning | 方法参数过多（默认 5 个） | SonarQube S107 |

#### 安全类（rules/security/java.yaml）

| 规则 Handler | 严重度 | 检查内容 | 行业对标 |
|-------------|--------|----------|---------|
| `no_sql_concat` | error | 禁止 SQL 字符串拼接（应参数化查询） | OWASP Injection, 阿里手册安全规约 |
| `no_reflection_in_controller` | error | Controller 禁止使用反射 | FindSecBugs |
| `require_input_validation` | error | @RequestBody 参数必须加 @Valid/@Validated | OWASP, 阿里手册安全规约 |

#### 命名类（rules/naming/java.yaml）

| 规则 Handler | 严重度 | 检查内容 | 行业对标 |
|-------------|--------|----------|---------|
| `boolean_naming` | warning | Boolean 变量应以 is/has/can/should 开头 | 阿里手册命名规约 |

#### 流程类

| 规则 Handler | 严重度 | 检查内容 | 行业对标 |
|-------------|--------|----------|---------|
| `process_check` | — | 由 hooks/CI 执行，代码扫描时 no-op | — |

## Git Hooks 自动安装

项目初始化时会自动执行 `git init` + `vibecoder hooks-install`，安装两个 hook：

| Hook | 功能 |
|------|------|
| `pre-commit` | 提交前运行规则校验，error 级阻止提交并输出违规 JSON，warning 级仅报告 |
| `commit-msg` | 校验提交消息首行非空且 <=72 字符 |

### pre-commit hook 工作流程

```
git commit
  → pre-commit hook 运行 harness 检查
    ├─ 通过 → 提交成功
    ├─ 仅有 warning → 打印警告，提交成功
    └─ 有 error → 输出 GAIA_VIOLATIONS_DETECTED=true + JSON 违规详情
      → AI 解析 error 级违规，用 Edit/Write 修复代码
      → warning 级仅报告，不触发 AI 修复
      → git add -A && git commit（重试 1）
        ├─ 通过 → 提交成功
        └─ 失败 → AI 再次修复
          → git add -A && git commit（重试 2）
            ├─ 通过 → 提交成功
            └─ 失败 → 让用户介入
```

### `/commit` Skill

使用 `/commit` 代替手动 `git commit`，封装了完整的三级治理流程：

1. `git add -A`
2. `git commit -m "消息"`
3. 如果 hook 拦截，解析违规 JSON，按 severity 分组
4. **error 级**：AI 根据违规类型修复代码，重新提交
5. **warning 级**：仅报告，不阻止提交，不触发 AI 修复
6. 重新暂存并提交，最多重试 2 次
7. 仍失败则报告 error 级违规让用户介入，warning 级提示择时优化

## Harness 自动修复能力

`--fix` 模式下，harness 会自动修复以下违规（仅 `error` 级别）：

| 违规类型 | 修复方式 |
|---------|---------|
| 缺少目录（src/test/java 等） | `mkdir -p` 创建 |
| 缺少 manifest 文件 | 创建 `{"entries": []}` |
| TODO/FIXME 标记 | 删除包含标记的行 |
| 禁止的 pom 依赖 | 移除 `<dependency>` 块 |
| 分层依赖违规 | 移除违规 import 行 |
| 违规 import | 移除违规 import 行 |
| 违规文本 | 删除违规文本 |
| 缺少测试 | 创建 stub 测试类 |

不可自动修复的违规（需 AI 或人工处理）：
- 缺少 pom.xml
- managed-zones 违规
- 大文件、超长方法、Helper 泛滥
- 命名规范违规、方法参数过多
- 空 catch 块、硬编码凭证
- SQL 拼接、输入校验缺失
- Boolean 命名不规范

## 两种架构模式

### lightweight-layered（轻量分层）

```
src/main/java/{package}/
├── {ProjectName}Application.java
├── interfaces/
│   └── rest/
│       ├── {Resource}Controller.java
│       ├── dto/
│       │   ├── {Resource}Request.java
│       │   └── {Resource}Response.java
│       └── assembler/
│           └── {Resource}Assembler.java
└── application/
    └── service/
        └── {Resource}ApplicationService.java
```

### full-ddd（完整 DDD）

```
src/main/java/{package}/
├── {ProjectName}Application.java
├── interfaces/
│   └── rest/
│       ├── {Resource}Controller.java
│       ├── dto/
│       │   ├── {Resource}Request.java
│       │   └── {Resource}Response.java
│       └── assembler/
│           └── {Resource}Assembler.java
├── application/
│   └── service/
│       └── {Resource}ApplicationService.java
├── domain/
│   └── model/
│       └── {Resource}View.java
└── infrastructure/
    └── repository/
        └── {Resource}Repository.java
```

## 三层配置体系

```
platform（平台基线）→ team（团队覆盖）→ project（项目配置）
```

- `configs/platform/default.yaml` — 平台级默认配置和红线规则
- `configs/teams/{team}.yaml` — 团队级覆盖
- `.gaia/vibecoding.yaml` — 项目级配置（不可绕过红线）

## 目录结构

```
vibecoder/
├── .codebuddy/skills/        # 6 个 CodeBuddy Skills
│   ├── project-init/          # 项目初始化（含 git init + hooks 安装）
│   ├── generate-rest-endpoint/
│   ├── generate-dto-assembler/
│   ├── commit/                # 提交代码，AI 修复 error 级违规
│   ├── rule-check/
│   │   ├── SKILL.md
│   │   ├── references/       # 规则和修复流程文档
│   │   └── scripts/
│   │       └── harness.py    # 独立校验脚本（18 项规则）
│   └── vibecoding-workflow/
├── src/vibecoder/            # Python CLI 与核心引擎
├── scaffolds/                # 标准脚手架（lightweight-layered, full-ddd）
├── templates/                # 增量模板（rest-endpoint, dto-assembler）
├── rules/                    # 规则定义（architecture, quality, security, naming）
│   ├── architecture/java.yaml
│   ├── quality/java.yaml
│   ├── security/java.yaml
│   └── naming/java.yaml
├── configs/                  # 平台与团队配置
├── harness/                  # Git hooks 与 CI 模板
│   ├── hooks/                # pre-commit, commit-msg
│   └── ci/                   # GitLab CI 模板
└── tests/                    # Python 单元测试
```

## 运行测试

```bash
pip install rich pyyaml pytest
PYTHONPATH=src pytest tests/ -v
```
