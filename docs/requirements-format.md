# vibecoder 需求文档格式说明

## 文件格式

需求文档使用 YAML 格式，示例如下：

```yaml
project:
  name: order-service
  package: com.gaia.order
  architecture: full-ddd        # lightweight-layered | full-ddd
  team: platform                # 可选，默认 platform

resources:
  - name: order
    templates:                  # 可选，默认 [rest-endpoint]
      - rest-endpoint
      - dto-assembler

  - name: product
    templates:
      - rest-endpoint
      - dto-assembler

  - name: inventory
    templates:
      - rest-endpoint

outputDir: ./out                # 可选，默认 ./out
```

## 字段说明

| 字段 | 必填 | 说明 |
|------|------|------|
| project.name | 是 | 工程名称 |
| project.package | 是 | Java 包名 |
| project.architecture | 否 | 架构模式，默认 lightweight-layered |
| project.team | 否 | 团队标识，默认 platform |
| resources[].name | 是 | 资源名称（自动转 PascalCase） |
| resources[].templates | 否 | 使用的模板列表，默认 [rest-endpoint] |
| outputDir | 否 | 输出目录，默认 ./out |

## 使用方式

```bash
vibecoder run --requirements requirements.yaml
```

工具会自动执行：
1. `init` — 创建标准工程
2. `generate` — 逐个资源生成模板代码
3. `check` — 执行规则检查
4. 输出执行报告
