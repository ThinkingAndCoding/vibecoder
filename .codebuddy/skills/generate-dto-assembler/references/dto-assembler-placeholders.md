# DTO/Assembler 模板占位符参考

## 资源级占位符

| 占位符 | 来源 | 计算方式 | 示例（resourceName="order-item"） |
|--------|------|----------|------|
| `__PACKAGE_NAME__` | .gaia/vibecoding.yaml | 原值 | `com.gaia.order` |
| `__PACKAGE_PATH__` | packageName | 将 `.` 替换为 `/` | `com/gaia/order` |
| `__RESOURCE_NAME__` | resourceName 输入 | slugify | `order-item` |
| `__RESOURCE_NAME_PASCAL__` | resourceName 输入 | PascalCase | `OrderItem` |
| `__RESOURCE_NAME_CAMEL__` | resourceName 输入 | camelCase | `orderItem` |

## 文件清单（按架构模式）

### lightweight-layered

生成 4 个文件：

1. `src/main/java/{PACKAGE_PATH}/interfaces/rest/dto/{RESOURCE_NAME_PASCAL}Request.java`
2. `src/main/java/{PACKAGE_PATH}/interfaces/rest/dto/{RESOURCE_NAME_PASCAL}Response.java`
3. `src/main/java/{PACKAGE_PATH}/interfaces/rest/assembler/{RESOURCE_NAME_PASCAL}Assembler.java`
4. `src/test/java/{PACKAGE_PATH}/interfaces/rest/assembler/{RESOURCE_NAME_PASCAL}AssemblerTest.java`

### full-ddd

生成 4 个文件（Assembler 引用 domain.model.View）：

1. `src/main/java/{PACKAGE_PATH}/interfaces/rest/dto/{RESOURCE_NAME_PASCAL}Request.java`
2. `src/main/java/{PACKAGE_PATH}/interfaces/rest/dto/{RESOURCE_NAME_PASCAL}Response.java`
3. `src/main/java/{PACKAGE_PATH}/interfaces/rest/assembler/{RESOURCE_NAME_PASCAL}Assembler.java` — import `{PACKAGE_NAME}.domain.model.{RESOURCE_NAME_PASCAL}View`
4. `src/test/java/{PACKAGE_PATH}/interfaces/rest/assembler/{RESOURCE_NAME_PASCAL}AssemblerTest.java` — import `{PACKAGE_NAME}.domain.model.{RESOURCE_NAME_PASCAL}View`
