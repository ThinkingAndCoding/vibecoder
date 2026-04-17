# 需求 YAML 格式说明

## 格式定义

```yaml
name: order-service              # 项目名称（必填）
package: com.gaia.order          # Java 包名（必填）
architecture: lightweight-layered  # 架构模式（必填）：lightweight-layered 或 full-ddd
team: platform                   # 团队标识（可选，默认 platform）
outputDir: /tmp/order-service    # 输出目录（可选，默认 {REPO_ROOT}/out/{name}）

resources:                       # 资源列表（必填，至少一个）
  - name: order                  # 资源名称（必填）
    templates:                   # 要生成的模板（可选，默认 ["rest-endpoint"]）
      - rest-endpoint
      - dto-assembler
  - name: product
    templates:
      - rest-endpoint
```

## 字段说明

### name
- 项目名称，用于目录名和项目标识
- 示例：`order-service`、`user-center`

### package
- Java 包名，必须符合 Java 包命名规范
- 示例：`com.gaia.order`、`com.gaia.user`

### architecture
- 架构模式，决定项目的分层结构
- `lightweight-layered`：轻量分层（interfaces.rest / application.service）
- `full-ddd`：完整 DDD（interfaces.rest / application.service / domain.model / infrastructure.repository）

### team
- 团队标识，用于加载团队级配置覆盖
- 可选，默认使用 `platform` 配置

### outputDir
- 项目输出目录
- 可选，默认为 `{REPO_ROOT}/out/{name}`

### resources
- 资源列表，定义要生成哪些模板代码
- 每个资源至少包含 `name`
- `templates` 可选，默认生成 `rest-endpoint`

### resource.name
- 资源名称，会转换为 PascalCase/camelCase/slug 形式
- 示例：`order` → `Order` / `order` / `order`；`order-item` → `OrderItem` / `orderItem` / `order-item`

### resource.templates
- 要为该资源生成的模板列表
- 可选值：`rest-endpoint`、`dto-assembler`
- 默认：`["rest-endpoint"]`

## 完整示例

```yaml
name: order-service
package: com.gaia.order
architecture: full-ddd
team: platform
outputDir: /tmp/order-service

resources:
  - name: order
    templates:
      - rest-endpoint
      - dto-assembler
  - name: product
    templates:
      - rest-endpoint
```

此需求将：
1. 初始化 `order-service` 项目（full-ddd 架构）
2. 为 `order` 生成 rest-endpoint + dto-assembler
3. 为 `product` 生成 rest-endpoint
4. 执行规则校验（含自动修复）
