# vibecoder

AI 协同研发治理平台 -- 提效与治理一体化。

## 核心能力

- **Skill**: 工程初始化、模板生成、规则检查等研发动作
- **Harness**: 架构约束、质量门禁、流程拦截、hooks、CI 模板
- **Assets**: 脚手架、模板、规则、配置等标准资产

## 快速开始

```bash
# 安装
pip install -e ".[dev]"

# 初始化 Java/Spring 工程
vibecoder init --project-name demo-service --package-name com.gaia.demo

# 生成 REST 端点模板
vibecoder generate --project-path ./demo-service --template-name rest-endpoint --resource-name order

# 生成 DTO/Assembler 模板
vibecoder generate --project-path ./demo-service --template-name dto-assembler --resource-name order

# 执行规则检查
vibecoder check --project-path ./demo-service

# 安装 Git Hooks
vibecoder hooks-install --project-path ./demo-service

# 运行测试
pytest tests/ -v
```

## 架构

```
用户 / AI 工具入口
        |
    skill-router
    /     |     \
init  generate  check
    |     |      |
  配置层       资产层
(platform/team/project)
    |
  Harness 层
(架构约束 / 质量门禁 / hooks / CI)
    |
  标准工程输出与反馈闭环
```

## 目录

- `src/vibecoder/` -- CLI 与核心引擎
- `scaffolds/` -- 标准脚手架资产
- `templates/` -- 增量模板资产
- `rules/` -- 架构、质量、流程规则（YAML 驱动）
- `configs/` -- 平台与团队配置
- `harness/` -- hooks 与 CI 模板
- `skills/` -- Skill 元数据定义
- `openapi/` -- OpenAPI 基线模板
