# vibecoder

AI 协同研发治理平台 — 通过 CodeBuddy Skills 生成符合规范的 Java/Spring Boot 项目，并自动校验和修复违规。

## 核心能力

- **Skills**: 6 个 CodeBuddy Skills，AI 交互时自动触发，生成规范代码
- **Harness**: 独立 Python 脚本，确定性执行 10 项规则检查，支持自动修复
- **Assets**: 脚手架、模板、规则、配置等标准资产，YAML 驱动
- **Git Hooks**: 项目初始化时自动安装 pre-commit / commit-msg hooks，提交即校验
- **AI 修复**: 提交时代理规则不通过，AI 自动修复代码，最多重试 2 次，仍失败则让用户介入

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

提交代码时使用 `/commit`，会自动触发规则检查；检查失败时 AI 自动修复，最多重试 2 次，仍失败则让用户介入。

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

# 生成文件：
#   src/main/java/.../interfaces/rest/OrderController.java
#   src/main/java/.../application/service/OrderApplicationService.java
#   src/test/java/.../interfaces/rest/OrderControllerTest.java

# 3. 生成 Order 资源的 DTO/Assembler
PYTHONPATH=src python3 -m vibecoder.cli generate \
  --project-path /tmp/demo/demo-order \
  --template-name dto-assembler \
  --resource-name Order

# 生成文件：
#   src/main/java/.../interfaces/rest/dto/OrderRequest.java
#   src/main/java/.../interfaces/rest/dto/OrderResponse.java
#   src/main/java/.../interfaces/rest/assembler/OrderAssembler.java
#   src/test/java/.../interfaces/rest/assembler/OrderAssemblerTest.java

# 4. 运行规则检查
python3 .codebuddy/skills/rule-check/scripts/harness.py \
  --repo-root . \
  --project-path /tmp/demo/demo-order

# 输出：
# {
#   "status": "passed",
#   "violations": [],
#   "fixed": [],
#   "iterations": 0
# }
```

## 6 个 Skills 说明

| Skill | 触发方式 | 功能 |
|-------|---------|------|
| `project-init` | `/project-init` | 从脚手架初始化 Java/Spring Boot 项目（自动 git init + hooks 安装） |
| `generate-rest-endpoint` | `/generate-rest-endpoint` | 生成 Controller + ApplicationService + Test |
| `generate-dto-assembler` | `/generate-dto-assembler` | 生成 Request/Response DTO + Assembler + Test |
| `commit` | `/commit` | 提交代码，自动触发规则校验，失败时 AI 修复（最多 2 次） |
| `rule-check` | `/rule-check` | 执行全部规则校验，自动修复违规（最多 2 轮） |
| `vibecoding-workflow` | `/vibecoding-workflow` | 从需求 YAML 一键完成初始化→生成→校验 |

## 10 项规则检查

| 规则 Handler | 严重度 | 检查内容 |
|-------------|--------|----------|
| `required_path` | error | 必需路径（pom.xml, .gaia/vibecoding.yaml, src/main/java, src/test/java） |
| `managed_zones` | error | 生成文件是否在受控目录内 |
| `forbidden_markers` | error | 禁止 TODO/FIXME 标记和禁止的 pom 依赖 |
| `tests_required` | error | 是否存在 Java 测试 |
| `layer_dependency` | error | 分层依赖违规（如 Controller 引用 Repository） |
| `naming_convention` | warning | 类命名规范（Controller/ApplicationService/Repository 后缀） |
| `large_file` | warning | 文件行数超限（默认 500 行） |
| `long_method` | warning | 方法行数超限（默认 80 行） |
| `helper_sprawl` | warning | Util/Helper/Manager 类过多（默认 3 个） |
| `process_check` | — | 由 hooks/CI 执行，代码扫描时 no-op |

## Git Hooks 自动安装

项目初始化时会自动执行 `git init` + `vibecoder hooks-install`，安装两个 hook：

| Hook | 功能 |
|------|------|
| `pre-commit` | 提交前运行规则校验，不通过则阻止提交并输出违规 JSON |
| `commit-msg` | 校验提交消息首行非空且 <=72 字符 |

### pre-commit hook 工作流程

```
git commit
  → pre-commit hook 运行 harness 检查
    ├─ 通过 → 提交成功
    └─ 失败 → 输出 GAIA_VIOLATIONS_DETECTED=true + JSON 违规详情
      → AI 解析违规，用 Edit/Write 修复代码
      → git add -A && git commit（重试 1）
        ├─ 通过 → 提交成功
        └─ 失败 → AI 再次修复
          → git add -A && git commit（重试 2）
            ├─ 通过 → 提交成功
            └─ 失败 → 让用户介入
```

### `/commit` Skill

使用 `/commit` 代替手动 `git commit`，封装了完整的检查→修复→重试流程：

1. `git add -A`
2. `git commit -m "消息"`
3. 如果 hook 拦截，解析违规 JSON
4. AI 根据违规类型修复代码
5. 重新暂存并提交，最多重试 2 次
6. 仍失败则报告违规让用户介入

## Harness 自动修复能力

`--fix` 模式下，harness 会自动修复以下违规（仅 `error` 级别）：

| 违规类型 | 修复方式 |
|---------|---------|
| 缺少目录（src/test/java 等） | `mkdir -p` 创建 |
| 缺少 manifest 文件 | 创建 `{"entries": []}` |
| TODO/FIXME 标记 | 删除包含标记的行 |
| 禁止的 pom 依赖 | 移除 `<dependency>` 块 |
| 分层依赖违规 | 移除违规 import 行 |
| 缺少测试 | 创建 stub 测试类 |

不可自动修复的违规（需 AI 或人工处理）：
- 缺少 pom.xml
- managed-zones 违规
- 大文件、超长方法、Helper 泛滥
- 命名规范违规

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
│   ├── commit/                # 提交代码，AI 修复违规
│   ├── rule-check/
│   │   ├── SKILL.md
│   │   ├── references/       # 规则和修复流程文档
│   │   └── scripts/
│   │       └── harness.py    # 独立校验脚本
│   └── vibecoding-workflow/
├── src/vibecoder/            # Python CLI 与核心引擎
├── scaffolds/                # 标准脚手架（lightweight-layered, full-ddd）
├── templates/                # 增量模板（rest-endpoint, dto-assembler）
├── rules/                    # 规则定义（architecture, quality, process）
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
