# 脚手架占位符替换参考

## 占位符替换规则

所有占位符遵循 `__NAME__` 约定（双下划线分隔，UPPER_SNAKE_CASE）。

### 项目级占位符（用于脚手架文件）

| 占位符 | 来源 | 计算方式 | 示例 |
|--------|------|----------|------|
| `__PROJECT_NAME__` | projectName 输入 | 原值 | `order-service` |
| `__PROJECT_NAME_PASCAL__` | projectName 输入 | 按非字母数字拆分，每段首字母大写后连接 | `OrderService` |
| `__PACKAGE_NAME__` | packageName 输入 | 原值 | `com.gaia.order` |
| `__PACKAGE_PATH__` | packageName 输入 | 将 `.` 替换为 `/` | `com/gaia/order` |
| `__ARCHITECTURE_MODE__` | architectureMode 输入 | 原值 | `lightweight-layered` |
| `__JAVA_VERSION__` | 合并配置 | `javaVersion`（默认 21） | `21` |
| `__SPRING_BOOT_VERSION__` | 合并配置 | `springBootVersion`（默认 4.0.3） | `4.0.3` |
| `__SCAFFOLD_VERSION__` | scaffold.yaml | `version` 字段 | `0.1.0` |
| `__BASE_DEPENDENCIES__` | scaffold.yaml 或配置 | 每个依赖渲染为 Maven dependency 块 | 见下方 |

### BASE_DEPENDENCIES 渲染

对 `baseDependencies`（来自 scaffold.yaml）或 `dependencyBundles.base`（来自配置）中的每个依赖：

```xml
        <dependency>
            <groupId>{groupId}</groupId>
            <artifactId>{artifactId}</artifactId>
        </dependency>
```

### 文件路径替换

占位符也会出现在目录和文件名中，应用相同的替换规则：

- `__PACKAGE_PATH__` 在目录路径中 → 如 `src/main/java/com/gaia/order/`
- `__PROJECT_NAME_PASCAL__` 在文件名中 → 如 `OrderServiceApplication.java`

### 工具函数

- **toPascalCase(value)**：按非字母数字字符拆分，每段首字母大写后连接。如 `order-service` → `OrderService`
- **toCamelCase(value)**：PascalCase 但首字母小写。如 `OrderService` → `orderService`
- **slugify(value)**：非字母数字替换为 `-`，转小写，去首尾 `-`。如 `Order Item` → `order-item`
- **toPackagePath(packageName)**：将 `.` 替换为 `/`。如 `com.gaia.demo` → `com/gaia/demo`

### 配置合并规则

三层配置深度合并：platform（基线）> team（覆盖）> project（实例）

- 平台默认配置是基线
- 团队配置可以在允许范围内覆盖平台默认
- 工程实例配置只能在白名单内选择
- 红线规则（redLineRules）不能被工程级配置关闭
