# REST Endpoint 模板占位符参考

## 资源级占位符

| 占位符 | 来源 | 计算方式 | 示例（resourceName="order-item"） |
|--------|------|----------|------|
| `__PACKAGE_NAME__` | .gaia/vibecoding.yaml | 原值 | `com.gaia.order` |
| `__PACKAGE_PATH__` | packageName | 将 `.` 替换为 `/` | `com/gaia/order` |
| `__RESOURCE_NAME__` | resourceName 输入 | slugify（小写，非字母数字替换为 `-`） | `order-item` |
| `__RESOURCE_NAME_PASCAL__` | resourceName 输入 | PascalCase | `OrderItem` |
| `__RESOURCE_NAME_CAMEL__` | resourceName 输入 | camelCase | `orderItem` |

## 文件清单（按架构模式）

### lightweight-layered

生成 3 个文件：

1. `src/main/java/{PACKAGE_PATH}/application/service/{RESOURCE_NAME_PASCAL}ApplicationService.java`
2. `src/main/java/{PACKAGE_PATH}/interfaces/rest/{RESOURCE_NAME_PASCAL}Controller.java`
3. `src/test/java/{PACKAGE_PATH}/interfaces/rest/{RESOURCE_NAME_PASCAL}ControllerTest.java`

### full-ddd

生成 5 个文件：

1. `src/main/java/{PACKAGE_PATH}/application/service/{RESOURCE_NAME_PASCAL}ApplicationService.java`
2. `src/main/java/{PACKAGE_PATH}/domain/model/{RESOURCE_NAME_PASCAL}View.java`
3. `src/main/java/{PACKAGE_PATH}/infrastructure/repository/{RESOURCE_NAME_PASCAL}Repository.java`
4. `src/main/java/{PACKAGE_PATH}/interfaces/rest/{RESOURCE_NAME_PASCAL}Controller.java`
5. `src/test/java/{PACKAGE_PATH}/interfaces/rest/{RESOURCE_NAME_PASCAL}ControllerTest.java`
